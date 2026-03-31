# 🏥 Modèle LSTM de Forecasting pour Commandes de Médicaments

## 📋 Description du Projet

Ce projet utilise un réseau LSTM (Long Short-Term Memory) pour prédire les quantités à commander pour les médicaments basé sur :
- **L'historique des ventes** Dolibarr
- **La saisonnalité** des médicaments (ex: Gaviscon en hiver, anti-allergiques au printemps)

## 📁 Structure du Projet

```
PFE/
├── prepare_dolibarr_data.py    # Préparation des données pour LSTM
├── train_lstm_model.py         # Entraînement du modèle LSTM
├── predict_orders.py           # Prédictions en production
├── README.md                   # Ce fichier
├── dolibarr_lstm_data/         # Données préparées (généré)
│   ├── X_sequences.npy         # Séquences d'entraînement
│   ├── y_targets.npy           # Cibles à prédire
│   ├── product_info.json       # Informations produits
│   ├── dolibarr_aggregated.csv # Données agrégées
│   └── products_summary.csv    # Résumé par produit
└── lstm_models/                # Modèles entraînés (généré)
    ├── best_model.keras        # Meilleur modèle
    ├── final_model.keras       # Modèle final
    ├── training_history.csv    # Historique d'entraînement
    ├── evaluation_metrics.json # Métriques d'évaluation
    └── predictions/            # Prédictions générées
```

## 🚀 Installation des Dépendances

```bash
pip install tensorflow pandas numpy scikit-learn matplotlib
```

## 📊 Données d'Entrée

Le fichier `Downloads/dolibarr_stock_sales_seasonal.csv` doit contenir :

```csv
date,product_ref,warehouse,qty_sold,unit_price_ht,total_ht
2024-01-01,AMOX-500-B12,Beja,48,11.5,552.0
2024-01-01,AMOX-500-B12,Bizerte,45,11.5,517.5
...
```

### Médicaments disponibles dans le dataset :
| Référence | Nom |
|-----------|-----|
| AMOX-500-B12 | Amoxicilline 500mg + Vitamine B12 |
| ASP-1000-B20 | Aspirine 1000mg |
| DOLI-1000-B8 | Doliprane 1000mg |
| GAV-SUSP-200 | Gaviscon Suspension |
| CETI-10-B15 | Cetirizine 10mg |
| SMEC-B30 | Smecta 30 sachets |
| AUG-1G-B8 | Augmentin 1g |
| EFFE-1000-B8 | Effervescent |
| FLU-600-B30 | Fluconazole 600mg |

## 🔧 ÉTAPE 1 : Préparation des Données

```bash
python PFE/prepare_dolibarr_data.py
```

**Ce script fait :**
- Charge les données Dolibarr
- Agrège par date et produit
- Extrait les features de saisonnalité (mois, saison, jour de semaine)
- Crée les séquences temporelles pour le LSTM
- Sauvegarde les données préparées

**Paramètres modifiables dans le script :**
```python
LOOKBACK_DAYS = 14    # Jours d'historique pour la prédiction
FORECAST_HORIZON = 7  # Jours à prédire
```

**Fichiers générés :**
- `X_sequences.npy` : Shape `(n_sequences, 14, 11)` - séquences d'entraînement
- `y_targets.npy` : Shape `(n_sequences, 7)` - ventes futures à prédire
- `dolibarr_aggregated.csv` : Données agrégées pour visualisation
- `products_summary.csv` : Statistiques par produit

## 🧠 ÉTAPE 2 : Entraînement du Modèle LSTM

```bash
python PFE/train_lstm_model.py
```

**Ce script fait :**
- Divise les données en Train/Val/Test
- Crée un modèle LSTM bidirectionnel
- Entraîne avec early stopping et réduction du learning rate
- Évalue sur le set de test
- Sauvegarde le modèle et les métriques

**Architecture du modèle :**
```
Input (14, 11)
    ↓
Bidirectional LSTM (128 units)
    ↓
Dropout (0.2)
    ↓
Bidirectional LSTM (64 units)
    ↓
Dropout (0.2)
    ↓
Dense (64, ReLU)
    ↓
Dense (7, Linear) → Sortie (7 jours de prédictions)
```

**Paramètres modifiables :**
```python
LSTM_UNITS = 128
DROPOUT_RATE = 0.2
LEARNING_RATE = 0.001
BATCH_SIZE = 32
EPOCHS = 100
```

**Métriques d'évaluation :**
- MSE (Mean Squared Error)
- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)
- R² (Coefficient de détermination)

## 🔮 ÉTAPE 3 : Prédictions en Production

```bash
python PFE/predict_orders.py --product AMOX-500-B12 --stock 50
```

**Options :**
```
--product    Référence du médicament (requis)
--stock      Stock actuel (requis)
--safety     Pourcentage de marge de sécurité (default: 0.20)
--leadtime   Délai de livraison en jours (default: 3)
```

**Exemple de sortie :**
```
============================================================
RAPPORT DE COMMANDE - AMOX-500-B12
============================================================
Date: 2025-03-24 10:30:00
============================================================

📊 PRÉDICTIONS DE VENTES (Prochains 7 jours):
   2025-03-25: 42.5 unités
   2025-03-26: 38.2 unités
   2025-03-27: 45.1 unités
   ...
   TOTAL: 295.4 unités

📦 CALCUL DE LA COMMANDE:
   Stock actuel:              50 unités
   Ventes horizon:            295.4 unités
   Ventes délai livraison:    126.6 unités
   Marge sécurité (20%):      84.4 unités
   ────────────────────────────────────────
   BESOIN TOTAL:              556.4 unités

============================================================
🎯 QUANTITÉ À COMMANDER: 557 unités
============================================================
```

## 📈 Formule de Calcul de la Commande

```
┌─────────────────────────────────────────────────────────┐
│ QUANTITÉ À COMMANDER =                                  │
│                                                         │
│   Ventes_prédites_horizon                               │
│ + Ventes_pendant_délai_livraison                        │
│ + Marge_sécurité (20%)                                  │
│ - Stock_actuel                                          │
│                                                         │
│ (si résultat négatif = pas de commande nécessaire)      │
└─────────────────────────────────────────────────────────┘
```

## 🔍 Personnalisation

### Modifier l'horizon de prédiction

Dans `prepare_dolibarr_data.py` :
```python
FORECAST_HORIZON = 14  # Prédire 14 jours au lieu de 7
```

### Modifier la fenêtre historique

```python
LOOKBACK_DAYS = 30  # Utiliser 30 jours d'historique
```

### Ajouter de nouveaux médicaments

Ajoutez simplement les données dans le fichier CSV Dolibarr avec le même format.

## 📊 Intégration Dolibarr

Pour connecter directement à Dolibarr, modifiez la fonction `get_recent_data()` dans `predict_orders.py` :

```python
def get_recent_data_from_dolibarr(product_ref, lookback=14):
    # Connexion à la base de données Dolibarr
    import mysql.connector
    conn = mysql.connector.connect(
        host="localhost",
        user="dolibarr",
        password="xxx",
        database="dolibarr"
    )
    # Query pour récupérer les ventes récentes
    # ...
```

## 🎯 Améliorations Possibles

1. **Multi-site** : Prédictions par entrepôt (Beja, Bizerte, Sousse, Tunis)
2. **Promotions** : Intégrer les données de promotions Dolibarr
3. **Épidémies** : Ajouter des features de santé publique (grippe, etc.)
4. **Fournisseurs** : Intégrer les délais par fournisseur
5. **API REST** : Créer une API Flask pour les prédictions

## 📚 Références

- [LSTM for Time Series Prediction](https://www.tensorflow.org/tutorials/structured_data/time_series)
- [Dolibarr API Documentation](https://wiki.dolibarr.org/index.php/REST_API)

## 👤 Auteur

[PSEUDO] - 2025

## 📄 Licence

Projet académique - PFE
