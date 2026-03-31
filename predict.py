"""
====================================================================
PRÉDICTION EN PRODUCTION (PyTorch) - VERSION AVEC FEATURES SIMPLIFIÉES
====================================================================
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import numpy as np
import pandas as pd
import json
import os
import argparse
from datetime import datetime, timedelta

import torch
import torch.nn as nn
from sklearn.preprocessing import MinMaxScaler
import joblib

# Import de la configuration
from config import (
    DATA_DIR, MODEL_DIR, FEATURES, FORECAST_HORIZON,
    SEQUENCE_LENGTH, SAFETY_STOCK_RATIO, get_season
)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# ============================================================
# 1. MODÈLE LSTM
# ============================================================
class LSTMPredictor(nn.Module):
    def __init__(self, input_size, hidden_size, num_layers, output_size, dropout=0.2):
        super(LSTMPredictor, self).__init__()

        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )

        self.fc1 = nn.Linear(hidden_size, 32)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(dropout)
        self.fc2 = nn.Linear(32, output_size)

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        last_out = lstm_out[:, -1, :]
        out = self.fc1(last_out)
        out = self.relu(out)
        out = self.dropout(out)
        out = self.fc2(out)
        return out


# ============================================================
# 2. CHARGEMENT DU MODÈLE
# ============================================================
def load_model():
    """Charge le modèle entraîné"""

    base_path = os.path.dirname(os.path.abspath(__file__))

    # Charger la config
    config_file = os.path.join(base_path, MODEL_DIR, 'model_config.json')
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            config = json.load(f)
    else:
        config = {
            'FORECAST_HORIZON': FORECAST_HORIZON,
            'SEQUENCE_LENGTH': SEQUENCE_LENGTH
        }

    # Charger le modèle
    model = LSTMPredictor(
        input_size=len(FEATURES),
        hidden_size=64,
        num_layers=2,
        output_size=config['FORECAST_HORIZON'],
        dropout=0.3
    )

    model.load_state_dict(torch.load(
        os.path.join(base_path, MODEL_DIR, 'best_model.pth'),
        weights_only=True,
        map_location=device
    ))
    model.eval()

    # Charger les scalers
    scaler_X = joblib.load(os.path.join(base_path, MODEL_DIR, 'scaler_X.joblib'))
    scaler_y = joblib.load(os.path.join(base_path, MODEL_DIR, 'scaler_y.joblib'))

    return model, scaler_X, scaler_y, config


# ============================================================
# 3. PRÉPARATION DES DONNÉES DE PRÉDICTION
# ============================================================
def prepare_features_for_prediction(historical_data, scaler_X):
    """Prépare les features pour la prédiction"""

    # Assurer la bonne forme
    if len(historical_data.shape) == 2:
        historical_data = historical_data.reshape(1, -1, len(FEATURES))

    # Normaliser
    original_shape = historical_data.shape
    scaled = scaler_X.transform(historical_data.reshape(-1, len(FEATURES)))
    scaled = scaled.reshape(original_shape)

    return torch.FloatTensor(scaled).to(device)


# ============================================================
# 4. PRÉDICTION
# ============================================================
def predict_sales(historical_data, model, scaler_X, scaler_y):
    """Prédit les ventes futures"""

    # Préparer les données
    X = prepare_features_for_prediction(historical_data, scaler_X)

    # Prédire
    with torch.no_grad():
        y_pred_scaled = model(X)

    # Inverse transform
    y_pred = scaler_y.inverse_transform(y_pred_scaled.cpu().numpy())

    return y_pred[0]


# ============================================================
# 5. CALCUL DE COMMANDE
# ============================================================
def calculate_order_quantity(predicted_sales, current_stock,
                            safety_ratio=SAFETY_STOCK_RATIO, lead_time=3):
    """Calcule la quantité à commander"""

    total_predicted = np.sum(predicted_sales)
    daily_avg = np.mean(predicted_sales)
    lead_time_sales = daily_avg * lead_time
    safety_stock = (total_predicted + lead_time_sales) * safety_ratio

    total_needed = total_predicted + lead_time_sales + safety_stock
    to_order = max(0, total_needed - current_stock)

    return {
        'total_horizon_sales': float(total_predicted),
        'lead_time_sales': float(lead_time_sales),
        'safety_stock': float(safety_stock),
        'total_needed': float(total_needed),
        'quantity_to_order': float(to_order),
        'quantity_to_order_rounded': int(np.ceil(to_order))
    }


# ============================================================
# 6. RÉCUPÉRER LES DONNÉES RÉCENTES
# ============================================================
def get_recent_data(product_ref, base_path=None):
    """Récupère les données récentes d'un produit"""

    if base_path is None:
        base_path = os.path.dirname(os.path.abspath(__file__))

    data_file = os.path.join(base_path, DATA_DIR, 'dolibarr_with_features.csv')

    if not os.path.exists(data_file):
        print(f"[WARNING] Fichier de données non trouvé: {data_file}")
        return None

    df = pd.read_csv(data_file)
    df['date'] = pd.to_datetime(df['date'])

    product_data = df[df['product_ref'] == product_ref].copy()
    if len(product_data) == 0:
        return None

    return product_data.sort_values('date').tail(SEQUENCE_LENGTH)


# ============================================================
# 7. PRÉPARER SÉQUENCE HISTORIQUE
# ============================================================
def prepare_historical_sequence(product_data, product_ref, base_path=None):
    """Prépare la séquence historique pour la prédiction"""

    if base_path is None:
        base_path = os.path.dirname(os.path.abspath(__file__))

    if product_data is None:
        # Utiliser des valeurs par défaut si pas de données
        print("[DEMO] Utilisation de données de démonstration...")
        historical_sales = np.random.randint(80, 120, size=SEQUENCE_LENGTH)
        unit_price = 10.0
        num_warehouses = 4
    else:
        historical_sales = product_data['qty_sold'].values
        unit_price = product_data['unit_price_ht'].values[0]
        num_warehouses = product_data['num_warehouses'].values[0]

    # Créer la séquence
    seq_data = np.zeros((SEQUENCE_LENGTH, len(FEATURES)))

    # Remplir les quantités vendues
    if len(historical_sales) >= SEQUENCE_LENGTH:
        seq_data[:, 0] = historical_sales[-SEQUENCE_LENGTH:]
    else:
        seq_data[:, 0] = np.mean(historical_sales)

    # Prix et entrepôts
    seq_data[:, 1] = unit_price
    seq_data[:, 2] = num_warehouses

    # Features temporelles pour la séquence historique
    end_date = datetime.now()
    for i in range(SEQUENCE_LENGTH):
        date = end_date - timedelta(days=SEQUENCE_LENGTH - i - 1)
        seq_data[i, 3] = date.month           # month
        seq_data[i, 4] = date.weekday()       # day_of_week
        seq_data[i, 5] = date.day             # day_of_month
        seq_data[i, 6] = (date.month - 1) // 3 + 1  # quarter
        seq_data[i, 7] = date.isocalendar()[1]     # week_of_year
        seq_data[i, 8] = 1 if date.weekday() >= 5 else 0  # is_weekend

    return seq_data


# ============================================================
# 8. GÉNÉRATION DES DATES DE PRÉDICTION
# ============================================================
def generate_prediction_dates(start_date=None, horizon=FORECAST_HORIZON):
    """Génère les dates pour les prédictions"""

    if start_date is None:
        start_date = datetime.now()

    dates = []
    for i in range(1, horizon + 1):
        d = start_date + timedelta(days=i)
        dates.append({
            'date': d.strftime('%Y-%m-%d'),
            'weekday': d.strftime('%A'),
            'month': d.month,
            'is_weekend': 1 if d.weekday() >= 5 else 0,
            'season': get_season(d.month)
        })
    return dates


# ============================================================
# 9. RAPPORT DÉTAILLÉ
# ============================================================
def generate_report(product_ref, result, current_stock, dates):
    """Génère un rapport détaillé"""

    report = f"""
{'='*60}
RAPPORT DE COMMANDE - {product_ref}
{'='*60}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*60}

[PRÉVISIONS] Ventes sur {FORECAST_HORIZON} jours:
"""
    # En-tête avec les dates
    for i, (pred, date_info) in enumerate(zip(result['daily_predictions'], dates)):
        season_emoji = "❄️" if date_info['season'] == 'Hiver' else \
                      "🌸" if date_info['season'] == 'Printemps' else \
                      "☀️" if date_info['season'] == 'Été' else "🍂"
        weekend = " (Week-end)" if date_info['is_weekend'] else ""
        report += f"   {date_info['date']} ({date_info['weekday']}): {pred:.1f} unités {season_emoji}{weekend}\n"

    report += f"""
   TOTAL: {result['total_horizon_sales']:.0f} unités

[CALCUL] Quantité à commander:
   Stock actuel:              {current_stock} unités
   Ventes horizon (7j):       {result['total_horizon_sales']:.0f} unités
   Ventes délai livraison:    {result['lead_time_sales']:.0f} unités
   Marge sécurité (20%):       {result['safety_stock']:.0f} unités
   ────────────────────────────────────────
   BESOIN TOTAL:              {result['total_needed']:.0f} unités

{'='*60}
[COMMANDE] QUANTITÉ À COMMANDER: {result['quantity_to_order_rounded']} unités
{'='*60}

{'📦 RECOMMANDER' if result['quantity_to_order_rounded'] > 0 else '✅ PAS DE COMMANDE'}
"""
    return report


# ============================================================
# FONCTION PRINCIPALE
# ============================================================
def main():
    parser = argparse.ArgumentParser(description='Prédiction de commande pour médicaments')
    parser.add_argument('--product', type=str, default='AMOX-500-B12',
                       help='Référence du produit')
    parser.add_argument('--stock', type=int, default=50,
                       help='Stock actuel')
    parser.add_argument('--safety', type=float, default=SAFETY_STOCK_RATIO,
                       help='Marge de sécurité (0.2 = 20%)')
    parser.add_argument('--leadtime', type=int, default=3,
                       help='Délai de livraison en jours')
    parser.add_argument('--demo', action='store_true',
                       help='Utiliser des données de démonstration')

    args = parser.parse_args()

    print("="*60)
    print(" PRÉDICTION DE COMMANDE")
    print("="*60)
    print(f"\nProduit: {args.product}")
    print(f"Stock actuel: {args.stock}")

    # Charger le modèle
    print("\n[LOAD] Chargement du modèle...")
    model, scaler_X, scaler_y, config = load_model()
    print(f"[OK] Modèle chargé")
    print(f"[INFO] Features: {len(FEATURES)} - {FEATURES}")
    print(f"[INFO] Horizon: {config['FORECAST_HORIZON']} jours")

    # Récupérer les données
    if args.demo:
        recent_data = None
    else:
        print(f"[DATA] Récupération des {SEQUENCE_LENGTH} derniers jours...")
        recent_data = get_recent_data(args.product)

        if recent_data is None:
            print(f"[WARNING] Produit {args.product} non trouvé dans les données")
            print("[INFO] Utilisation de données de démonstration")
            recent_data = None

    # Préparer la séquence historique
    seq_data = prepare_historical_sequence(recent_data, args.product)

    # Prédire
    print("[PRED] Prédiction en cours...")
    predicted = predict_sales(seq_data, model, scaler_X, scaler_y)

    # Calculer la commande
    order = calculate_order_quantity(predicted, args.stock, args.safety, args.leadtime)

    # Générer les dates
    dates = generate_prediction_dates()

    # Afficher le rapport
    report = generate_report(args.product, order, args.stock, dates)
    print(report)

    # Sauvegarder
    report_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             MODEL_DIR, 'predictions')
    os.makedirs(report_dir, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # Fichier texte
    txt_file = os.path.join(report_dir, f"order_{args.product}_{timestamp}.txt")
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write(report)

    # Fichier JSON
    json_data = {
        'product_ref': args.product,
        'current_stock': args.stock,
        'timestamp': datetime.now().isoformat(),
        'predictions': [
            {'date': d['date'], 'predicted_qty': float(p)}
            for d, p in zip(dates, predicted)
        ],
        'summary': {
            'total_predicted': order['total_horizon_sales'],
            'lead_time_sales': order['lead_time_sales'],
            'safety_stock': order['safety_stock'],
            'total_needed': order['total_needed'],
            'quantity_to_order': order['quantity_to_order_rounded']
        }
    }

    json_file = os.path.join(report_dir, f"order_{args.product}_{timestamp}.json")
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2, ensure_ascii=False)

    print(f"\n[SAVE] Rapport sauvegardé:")
    print(f"       → {txt_file}")
    print(f"       → {json_file}")


if __name__ == "__main__":
    main()
