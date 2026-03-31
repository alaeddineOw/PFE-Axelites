"""
====================================================================
PRÉPARATION DES DONNÉES DOLIBARR POUR LSTM
====================================================================
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import numpy as np
import pandas as pd
import os
from datetime import datetime
from config import (
    DATA_DIR, RAW_DATA_DIR, FEATURES, TARGET,
    SEQUENCE_LENGTH, FORECAST_HORIZON
)

# ============================================================
# 1. CHARGEMENT DES DONNÉES BRUTES
# ============================================================
def load_raw_data():
    """Charge les données brutes de Dolibarr"""

    print("[LOAD] Chargement des données brutes...")

    # Créer le répertoire de données s'il n'existe pas
    os.makedirs(DATA_DIR, exist_ok=True)

    # Chemin vers les données brutes
    raw_file = os.path.join(RAW_DATA_DIR, 'llx_product_stock.csv')

    if os.path.exists(raw_file):
        df = pd.read_csv(raw_file, sep=';', encoding='utf-8')
        print(f"[OK] Données chargées: {len(df)} lignes")
        return df
    else:
        print(f"[GEN] Génération de données de démonstration...")
        return generate_demo_data()


def generate_demo_data():
    """Génère des données de démonstration si aucun fichier Dolibarr"""

    products = [
        ('AMOX-500-B12', 'Amoxicilline 500mg', 11.5),
        ('ASP-1000-B20', 'Aspirine 1000mg', 7.2),
        ('AUG-1G-B8', 'Augmentin 1g', 26.5),
        ('CETI-10-B15', 'Cétirizine 10mg', 6.8),
        ('DOLI-1000-B8', 'Doliprane 1000mg', 4.2),
        ('EFFE-1000-B8', 'Effexor', 4.1),
        ('FLU-600-B30', 'Flucaril 600mg', 15.5),
        ('GAV-SUSP-200', 'Gaviscon Suspension', 11.5),
        ('SMEC-B30', 'Smecta', 8.0),
    ]

    # Générer des données pour 2 ans
    data = []
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)

    for product_ref, product_name, price in products:
        for i in range((end_date - start_date).days + 1):
            date = start_date + pd.Timedelta(days=i)

            # Simuler des ventes saisonnières
            base_qty = np.random.randint(50, 100)

            # Pics hivernaux (grippes)
            if date.month in [12, 1, 2]:
                base_qty += np.random.randint(20, 50)

            # Pics estivaux (allergies)
            elif date.month in [6, 7, 8]:
                base_qty += np.random.randint(10, 30)

            # Week-end légèrement plus bas
            if date.weekday() >= 5:
                base_qty -= np.random.randint(5, 15)

            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'product_ref': product_ref,
                'product_name': product_name,
                'qty_sold': max(10, base_qty),
                'unit_price_ht': price,
                'num_warehouses': 4
            })

    df = pd.DataFrame(data)
    print(f"[OK] Données de demo générées: {len(df)} lignes")

    return df


# ============================================================
# 2. NETTOYAGE ET AGGREGATION
# ============================================================
def clean_and_aggregate(df):
    """Nettoie et agrège les données par jour et produit"""

    print("[CLEAN] Nettoyage et agrégation...")

    # Convertir la date
    df['date'] = pd.to_datetime(df['date'])

    # Agréger par date et produit
    df_agg = df.groupby(['date', 'product_ref']).agg({
        'qty_sold': 'sum',
        'unit_price_ht': 'first',
        'num_warehouses': 'first'
    }).reset_index()

    print(f"[OK] Après agrégation: {len(df_agg)} lignes")

    return df_agg


# ============================================================
# 3. EXTRACTION DES FEATURES TEMPORELLES
# ============================================================
def extract_temporal_features(df):
    """Extrait les features temporelles (sans one-hot saison)"""

    print("[FEAT] Extraction des features temporelles...")

    # Features temporelles
    df['month'] = df['date'].dt.month
    df['day_of_week'] = df['date'].dt.dayofweek
    df['day_of_month'] = df['date'].dt.day
    df['quarter'] = df['date'].dt.quarter
    df['week_of_year'] = df['date'].dt.isocalendar().week.astype(int)

    # Feature week-end
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)

    # Trier par date et produit
    df = df.sort_values(['product_ref', 'date'])

    print(f"[OK] Features extraites: {len(FEATURES)} features")

    return df


# ============================================================
# 4. NORMALISATION PAR PRODUIT
# ============================================================
def normalize_by_product(df):
    """Normalise les features par produit"""

    print("[NORM] Normalisation par produit...")

    df_normalized = df.copy()

    # Normaliser qty_sold par produit (Z-score)
    for product in df['product_ref'].unique():
        mask = df['product_ref'] == product
        mean_qty = df.loc[mask, 'qty_sold'].mean()
        std_qty = df.loc[mask, 'qty_sold'].std()
        df_normalized.loc[mask, 'qty_sold_norm'] = (
            df.loc[mask, 'qty_sold'] - mean_qty
        ) / (std_qty + 1e-8)

    return df_normalized


# ============================================================
# 5. CRÉATION DES SÉQUENCES LSTM
# ============================================================
def create_sequences(df, sequence_length=SEQUENCE_LENGTH,
                    forecast_horizon=FORECAST_HORIZON):
    """Crée les séquences pour LSTM"""

    print(f"[SEQ] Création des séquences (seq_len={sequence_length}, "
          f"forecast={forecast_horizon})...")

    sequences_X = []
    sequences_y = []

    # Pour chaque produit
    products = df['product_ref'].unique()
    print(f"[SEQ] Traitement de {len(products)} produits...")

    for product in products:
        product_data = df[df['product_ref'] == product].reset_index(drop=True)

        # Vérifier qu'il y a assez de données
        if len(product_data) < sequence_length + forecast_horizon:
            print(f"[SKIP] {product}: données insuffisantes "
                  f"({len(product_data)} lignes)")
            continue

        # Sélectionner uniquement les features numériques
        features = product_data[FEATURES].values

        # Créer les séquences
        for i in range(len(features) - sequence_length - forecast_horizon + 1):
            # Séquence d'entrée
            X = features[i:i + sequence_length]
            # Cible: quantité vendue sur les n jours suivants
            y = features[i + sequence_length:
                        i + sequence_length + forecast_horizon, 0]  # col 0 = qty_sold

            sequences_X.append(X)
            sequences_y.append(y)

    X = np.array(sequences_X)
    y = np.array(sequences_y)

    print(f"[OK] Séquences créées: X={X.shape}, y={y.shape}")

    return X, y


# ============================================================
# 6. SAUVEGARDE DES DONNÉES
# ============================================================
def save_data(df, X, y):
    """Sauvegarde toutes les données"""

    print("[SAVE] Sauvegarde des données...")

    os.makedirs(DATA_DIR, exist_ok=True)

    # Sauvegarder le DataFrame avec features
    df.to_csv(os.path.join(DATA_DIR, 'dolibarr_with_features.csv'),
              index=False, encoding='utf-8')

    # Sauvegarder les séquences
    np.save(os.path.join(DATA_DIR, 'X_sequences_fixed.npy'), X)
    np.save(os.path.join(DATA_DIR, 'y_targets_fixed.npy'), y)

    # Sauvegarder les stats
    stats = {
        'num_sequences': len(X),
        'sequence_length': X.shape[1],
        'num_features': X.shape[2],
        'forecast_horizon': y.shape[1],
        'features': FEATURES,
        'target': TARGET
    }

    import json
    with open(os.path.join(DATA_DIR, 'data_stats.json'), 'w') as f:
        json.dump(stats, f, indent=2)

    print(f"[OK] Données sauvegardées dans {DATA_DIR}/")
    print(f"[INFO] {stats}")


# ============================================================
# FONCTION PRINCIPALE
# ============================================================
def main():
    print("="*60)
    print(" PRÉPARATION DES DONNÉES DOLIBARR")
    print("="*60)

    # 1. Charger les données
    df = load_raw_data()

    # 2. Nettoyer et agréger
    df = clean_and_aggregate(df)

    # 3. Extraire les features temporelles
    df = extract_temporal_features(df)

    # 4. Normaliser
    df = normalize_by_product(df)

    # 5. Créer les séquences
    X, y = create_sequences(df)

    # 6. Sauvegarder
    save_data(df, X, y)

    print("\n" + "="*60)
    print(" [OK] PRÉPARATION TERMINÉE!")
    print("="*60)


if __name__ == "__main__":
    main()
