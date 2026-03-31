"""
====================================================================
CONFIGURATION GLOBALE - MODÈLE LSTM PRÉDICTION MÉDICAMENTS
====================================================================
"""

import os

# ============================================================
# CHEMINS
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'dolibarr_lstm_data')
MODEL_DIR = os.path.join(BASE_DIR, 'lstm_models_pytorch')
RAW_DATA_DIR = os.path.join(BASE_DIR, 'dolibarr_clean')

# ============================================================
# HYPERPARAMÈTRES DU MODÈLE
# ============================================================
LSTM_HIDDEN = 64
LSTM_LAYERS = 2
DROPOUT = 0.3
LEARNING_RATE = 0.01
BATCH_SIZE = 16
EPOCHS = 50

# ============================================================
# SÉQUENCE ET PRÉDICTION
# ============================================================
SEQUENCE_LENGTH = 12      # Nombre de jours historiques utilisés
FORECAST_HORIZON = 7       # Nombre de jours à prédire

# ============================================================
# FEATURES UTILISÉES (9 features - sans season one-hot)
# ============================================================
FEATURES = [
    'qty_sold',        # Cible - Quantité vendue
    'unit_price_ht',   # Prix unitaire
    'num_warehouses',  # Nombre d'entrepôts
    'month',           # Mois (1-12) - capture saisonnalité
    'day_of_week',     # Jour de semaine (0-6)
    'day_of_month',    # Jour du mois (1-31)
    'quarter',         # Trimestre (1-4)
    'week_of_year',    # Semaine de l'année (1-52)
    'is_weekend',      # Si week-end (0/1)
]

TARGET = 'qty_sold'

# ============================================================
# SAISONNALITÉ (référence)
# ============================================================
SEASONS = {
    'Printemps': [3, 4, 5],   # Mars, Avril, Mai
    'Été': [6, 7, 8],          # Juin, Juillet, Août
    'Automne': [9, 10, 11],    # Septembre, Octobre, Novembre
    'Hiver': [12, 1, 2]        # Décembre, Janvier, Février
}

def get_season(month: int) -> str:
    """Retourne la saison à partir du mois"""
    for season, months in SEASONS.items():
        if month in months:
            return season
    return 'Inconnu'

# ============================================================
# EARLY STOPPING
# ============================================================
PATIENCE = 10  # Arrêt si pas d'amélioration après 10 epochs

# ============================================================
# CALCUL COMMANDE
# ============================================================
SAFETY_STOCK_RATIO = 0.2  # Marge de sécurité de 20%
