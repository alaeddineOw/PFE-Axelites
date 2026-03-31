"""
====================================================================
PRÉDICTION SIMPLIFIÉE - VERSION AVEC CONFIG CENTRALISÉE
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
import joblib

from config import (
    DATA_DIR, MODEL_DIR, FEATURES, FORECAST_HORIZON,
    SEQUENCE_LENGTH, SAFETY_STOCK_RATIO, get_season
)


class LSTMPredictor(nn.Module):
    def __init__(self, input_size, hidden_size, num_layers, output_size, dropout=0.2):
        super(LSTMPredictor, self).__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers,
                           batch_first=True, dropout=dropout if num_layers > 1 else 0)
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


def load_model():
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

    # Charger les scalers
    scaler_X = joblib.load(os.path.join(base_path, MODEL_DIR, 'scaler_X.joblib'))
    scaler_y = joblib.load(os.path.join(base_path, MODEL_DIR, 'scaler_y.joblib'))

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
        weights_only=True
    ))
    model.eval()

    return model, scaler_X, scaler_y, config


def prepare_sequence_from_file():
    """Utilise les séquences déjà préparées dans les fichiers"""
    base_path = os.path.dirname(os.path.abspath(__file__))
    X_all = np.load(os.path.join(base_path, DATA_DIR, 'X_sequences_fixed.npy'))

    # Prendre une séquence aléatoire ou la première
    X = X_all[0:1]  # Première séquence
    return X


def predict(model, scaler_X, scaler_y, X, current_stock, safety_pct=SAFETY_STOCK_RATIO, lead_time=3):
    # Normaliser X
    X_scaled = scaler_X.transform(X.reshape(-1, len(FEATURES)))
    X_scaled = X_scaled.reshape(1, SEQUENCE_LENGTH, len(FEATURES))

    X_tensor = torch.FloatTensor(X_scaled)

    with torch.no_grad():
        y_pred_scaled = model(X_tensor)

    y_pred = scaler_y.inverse_transform(y_pred_scaled.numpy())[0]

    total_sales = np.sum(y_pred)
    daily_avg = np.mean(y_pred)
    lead_time_sales = daily_avg * lead_time
    safety_stock = (total_sales + lead_time_sales) * safety_pct
    total_needed = total_sales + lead_time_sales + safety_stock
    order_qty = max(0, total_needed - current_stock)

    return {
        'daily_predictions': y_pred.tolist(),
        'total_horizon_sales': float(total_sales),
        'lead_time_sales': float(lead_time_sales),
        'safety_stock': float(safety_stock),
        'order_quantity': float(order_qty),
        'order_quantity_rounded': int(np.ceil(order_qty))
    }


def main():
    parser = argparse.ArgumentParser(description='Prédiction simplifiée de commande')
    parser.add_argument('--product', type=str, default='AMOX-500-B12',
                       help='Référence du produit')
    parser.add_argument('--stock', type=int, default=50,
                       help='Stock actuel')
    parser.add_argument('--safety', type=float, default=SAFETY_STOCK_RATIO,
                       help='Marge de sécurité (0.2 = 20%%)')
    parser.add_argument('--leadtime', type=int, default=3,
                       help='Délai livraison (jours)')
    args = parser.parse_args()

    print("="*60)
    print(" PRÉDICTION SIMPLIFIÉE")
    print("="*60)
    print(f"\nProduit: {args.product}")
    print(f"Stock actuel: {args.stock}")

    print("\n[LOAD] Chargement du modèle...")
    model, scaler_X, scaler_y, config = load_model()
    print(f"[OK] Modèle chargé")
    print(f"[INFO] Features: {len(FEATURES)}")
    print(f"[INFO] Horizon: {config['FORECAST_HORIZON']} jours")

    print(f"[DATA] Préparation des données...")
    X = prepare_sequence_from_file()
    print(f"[OK] Séquence préparée: shape {X.shape}")

    print("[PRED] Prédiction en cours...")
    result = predict(model, scaler_X, scaler_y, X, args.stock, args.safety, args.leadtime)

    # Générer les dates avec emojis de saison
    dates = []
    for i in range(len(result['daily_predictions'])):
        d = datetime.now() + timedelta(days=i+1)
        season = get_season(d.month)
        emoji = "❄️" if season == 'Hiver' else "🌸" if season == 'Printemps' else "☀️" if season == 'Été' else "🍂"
        dates.append({
            'date': d.strftime('%Y-%m-%d'),
            'weekday': d.strftime('%A'),
            'season': season,
            'emoji': emoji
        })

    report = f"""
{'='*60}
RAPPORT DE COMMANDE - {args.product}
{'='*60}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*60}

[PRÉVISIONS] Ventes sur {config['FORECAST_HORIZON']} jours:
"""
    for i, pred in enumerate(result['daily_predictions']):
        d = dates[i]
        report += f"   {d['date']} ({d['weekday']}): {pred:.1f} unités {d['emoji']}\n"

    report += f"""
   TOTAL: {result['total_horizon_sales']:.0f} unités

[CALCUL] Quantité à commander:
   Stock actuel:              {args.stock} unités
   Ventes horizon (7j):       {result['total_horizon_sales']:.0f} unités
   Ventes délai livraison:    {result['lead_time_sales']:.0f} unités
   Marge sécurité ({args.safety*100:.0f}%):      {result['safety_stock']:.0f} unités
   ────────────────────────────────────────
   BESOIN TOTAL:              {result['total_horizon_sales'] + result['lead_time_sales'] + result['safety_stock']:.0f} unités

{'='*60}
[COMMANDE] QUANTITÉ À COMMANDER: {result['order_quantity_rounded']} unités
{'='*60}

{'📦 RECOMMANDER' if result['order_quantity_rounded'] > 0 else '✅ PAS DE COMMANDE'}
"""
    print(report)

    # Sauvegarder
    base_path = os.path.dirname(os.path.abspath(__file__))
    report_dir = os.path.join(base_path, MODEL_DIR, 'predictions')
    os.makedirs(report_dir, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # Fichier texte
    with open(os.path.join(report_dir, f"order_{args.product}_{timestamp}.txt"), 'w', encoding='utf-8') as f:
        f.write(report)

    # Fichier JSON
    with open(os.path.join(report_dir, f"order_{args.product}_{timestamp}.json"), 'w', encoding='utf-8') as f:
        json.dump({
            'product_ref': args.product,
            'current_stock': args.stock,
            'timestamp': datetime.now().isoformat(),
            'predictions': result
        }, f, indent=2)

    print(f"\n[SAVE] Rapport sauvegardé dans: {report_dir}")


if __name__ == "__main__":
    main()
