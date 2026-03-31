"""
====================================================================
MODÈLE LSTM POUR PRÉDICTION (PyTorch) - VERSION AVEC CONFIG CENTRALISÉE
====================================================================
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import numpy as np
import pandas as pd
import json
import os
from datetime import datetime

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, MinMaxScaler
import matplotlib.pyplot as plt

# Import de la configuration
from config import (
    DATA_DIR, MODEL_DIR,
    LSTM_HIDDEN, LSTM_LAYERS, DROPOUT,
    LEARNING_RATE, BATCH_SIZE, EPOCHS,
    FORECAST_HORIZON, SEQUENCE_LENGTH, FEATURES, TARGET,
    PATIENCE, SAFETY_STOCK_RATIO
)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"[DEVICE] Using: {device}")

# ============================================================
# 1. CHARGEMENT ET NETTOYAGE DES DONNÉES
# ============================================================
def load_and_clean_data(data_dir):
    """Charge et nettoie les données"""

    print("[LOAD] Chargement des données...")
    base_path = os.path.dirname(os.path.abspath(__file__))

    # Charger les stats
    stats_file = os.path.join(base_path, data_dir, 'data_stats.json')
    if os.path.exists(stats_file):
        with open(stats_file, 'r') as f:
            stats = json.load(f)
        print(f"[INFO] Stats: {json.dumps(stats, indent=2)}")

    # Utiliser les fichiers corrigés
    X = np.load(os.path.join(base_path, data_dir, 'X_sequences_fixed.npy'))
    y = np.load(os.path.join(base_path, data_dir, 'y_targets_fixed.npy'))

    print(f"[RAW] X shape: {X.shape}, y shape: {y.shape}")
    print(f"[INFO] Nombre de features: {X.shape[2]}")
    print(f"[INFO] Features utilisées: {FEATURES}")

    # Nettoyer les données
    print("[CLEAN] Nettoyage des données...")
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
    y = np.nan_to_num(y, nan=0.0, posinf=0.0, neginf=0.0)

    # Vérifier les valeurs
    print(f"[CHECK] X - min: {X.min():.2f}, max: {X.max():.2f}, mean: {X.mean():.2f}")
    print(f"[CHECK] y - min: {y.min():.2f}, max: {y.max():.2f}, mean: {y.mean():.2f}")

    return X, y


# ============================================================
# 2. DATASET
# ============================================================
class TimeSeriesDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.FloatTensor(X)
        self.y = torch.FloatTensor(y)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


# ============================================================
# 3. MODÈLE LSTM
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
# 4. PRÉPARATION DES DONNÉES
# ============================================================
def prepare_data(X, y):
    """Prépare les données pour l'entraînement"""

    print("\n[PREP] Préparation des données...")

    # Diviser
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=False
    )

    X_train, X_val, y_train, y_val = train_test_split(
        X_train, y_train, test_size=0.1, random_state=42, shuffle=False
    )

    print(f"[SPLIT] Train: {X_train.shape[0]}, Val: {X_val.shape[0]}, Test: {X_test.shape[0]}")

    # Normaliser avec MinMaxScaler
    scaler_X = MinMaxScaler()
    scaler_y = MinMaxScaler()

    # Reshape pour scaler
    X_train_reshaped = X_train.reshape(-1, X_train.shape[-1])
    X_train_scaled = scaler_X.fit_transform(X_train_reshaped)
    X_train = X_train_scaled.reshape(X_train.shape)

    X_val_reshaped = X_val.reshape(-1, X_val.shape[-1])
    X_val = scaler_X.transform(X_val_reshaped).reshape(X_val.shape)

    X_test_reshaped = X_test.reshape(-1, X_test.shape[-1])
    X_test = scaler_X.transform(X_test_reshaped).reshape(X_test.shape)

    # Scaler y
    y_train = scaler_y.fit_transform(y_train)
    y_val = scaler_y.transform(y_val)
    y_test = scaler_y.transform(y_test)

    # Créer les datasets
    train_dataset = TimeSeriesDataset(X_train, y_train)
    val_dataset = TimeSeriesDataset(X_val, y_val)
    test_dataset = TimeSeriesDataset(X_test, y_test)

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE)

    return train_loader, val_loader, test_loader, scaler_X, scaler_y


# ============================================================
# 5. ENTRAÎNEMENT
# ============================================================
def train_model(model, train_loader, val_loader, model_dir):
    """Entraîne le modèle"""

    print(f"\n[TRAIN] Entraînement...")
    print(f"   Epochs: {EPOCHS}, LR: {LEARNING_RATE}, Batch: {BATCH_SIZE}")
    print(f"   Hidden: {LSTM_HIDDEN}, Layers: {LSTM_LAYERS}, Dropout: {DROPOUT}")

    base_path = os.path.dirname(os.path.abspath(__file__))
    save_path = os.path.join(base_path, model_dir)
    os.makedirs(save_path, exist_ok=True)

    model = model.to(device)

    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

    history = {'train_loss': [], 'val_loss': []}

    best_val_loss = float('inf')
    patience_counter = 0

    for epoch in range(EPOCHS):
        # Training
        model.train()
        train_loss = 0

        for X_batch, y_batch in train_loader:
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)

            optimizer.zero_grad()
            outputs = model(X_batch)
            loss = criterion(outputs, y_batch)

            if torch.isnan(loss):
                print(f"[WARNING] NaN loss at epoch {epoch+1}")
                continue

            loss.backward()

            # Gradient clipping
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)

            optimizer.step()
            train_loss += loss.item()

        train_loss /= len(train_loader)

        # Validation
        model.eval()
        val_loss = 0

        with torch.no_grad():
            for X_batch, y_batch in val_loader:
                X_batch = X_batch.to(device)
                y_batch = y_batch.to(device)
                outputs = model(X_batch)
                loss = criterion(outputs, y_batch)

                if not torch.isnan(loss):
                    val_loss += loss.item()

        val_loss /= len(val_loader)

        history['train_loss'].append(train_loss)
        history['val_loss'].append(val_loss)

        if (epoch + 1) % 5 == 0:
            print(f"   Epoch {epoch+1}/{EPOCHS} - Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")

        # Early stopping
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            torch.save(model.state_dict(),
                      os.path.join(save_path, 'best_model.pth'))
        else:
            patience_counter += 1

        if patience_counter >= PATIENCE:
            print(f"[EARLY STOP] Arrêt à l'epoch {epoch+1}")
            break

    # Sauvegarder l'historique
    pd.DataFrame(history).to_csv(os.path.join(save_path, 'history.csv'), index=False)

    return model, history


# ============================================================
# 6. ÉVALUATION
# ============================================================
def evaluate_model(model, test_loader, scaler_y, model_dir):
    """Évalue le modèle"""

    print("\n[EVAL] Évaluation...")

    model.eval()
    y_pred_list = []
    y_true_list = []

    with torch.no_grad():
        for X_batch, y_batch in test_loader:
            X_batch = X_batch.to(device)
            outputs = model(X_batch)
            y_pred_list.append(outputs.cpu().numpy())
            y_true_list.append(y_batch.numpy())

    y_pred = np.concatenate(y_pred_list)
    y_true = np.concatenate(y_true_list)

    # Inverse transform
    y_pred_orig = scaler_y.inverse_transform(y_pred)
    y_true_orig = scaler_y.inverse_transform(y_true)

    # Métriques
    mse = np.mean((y_true_orig - y_pred_orig) ** 2)
    mae = np.mean(np.abs(y_true_orig - y_pred_orig))
    rmse = np.sqrt(mse)

    print(f"[OK] MSE: {mse:.2f}, MAE: {mae:.2f}, RMSE: {rmse:.2f}")

    # Visualiser
    plot_predictions(y_true_orig, y_pred_orig,
                    os.path.join(os.path.dirname(os.path.abspath(__file__)), model_dir))

    return {'mse': float(mse), 'mae': float(mae), 'rmse': float(rmse)}, y_pred_orig


# ============================================================
# 7. VISUALISATION
# ============================================================
def plot_predictions(y_true, y_pred, save_path):
    """Trace les prédictions"""

    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    axes = axes.flatten()

    for i in range(min(6, len(y_true))):
        axes[i].plot(y_true[i], 'o-', label='Réel', markersize=4)
        axes[i].plot(y_pred[i], 's-', label='Prédit', markersize=4)
        axes[i].set_title(f'Sample {i+1}')
        axes[i].legend()
        axes[i].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(save_path, 'predictions.png'), dpi=150)
    plt.close()
    print("[CHART] Prédictions sauvegardées")


# ============================================================
# 8. SUGGESTION DE COMMANDE
# ============================================================
def calculate_order_quantity(predicted_sales, current_stock,
                            safety_ratio=SAFETY_STOCK_RATIO):
    """Calcule la quantité à commander"""

    total_predicted = np.sum(predicted_sales)
    safety_stock = total_predicted * safety_ratio
    to_order = max(0, total_predicted - current_stock + safety_stock)

    return {
        'predicted_sales': float(total_predicted),
        'current_stock': current_stock,
        'safety_stock': float(safety_stock),
        'quantity_to_order': float(to_order)
    }


# ============================================================
# FONCTION PRINCIPALE
# ============================================================
def main():
    print("="*60)
    print(" ENTRAÎNEMENT LSTM (PyTorch v3 - Config Centralisée)")
    print("="*60)

    # 1. Charger les données
    X, y = load_and_clean_data(DATA_DIR)

    # 2. Préparer
    train_loader, val_loader, test_loader, scaler_X, scaler_y = prepare_data(X, y)

    # 3. Créer le modèle
    model = LSTMPredictor(
        input_size=X.shape[2],
        hidden_size=LSTM_HIDDEN,
        num_layers=LSTM_LAYERS,
        output_size=FORECAST_HORIZON,
        dropout=DROPOUT
    )

    print(f"\n[MODEL] Paramètres: {sum(p.numel() for p in model.parameters()):,}")

    # 4. Entraîner
    model, history = train_model(model, train_loader, val_loader, MODEL_DIR)

    # 5. Charger le meilleur modèle
    model.load_state_dict(torch.load(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), MODEL_DIR, 'best_model.pth'),
        weights_only=True
    ))

    # 6. Évaluer
    metrics, y_pred = evaluate_model(model, test_loader, scaler_y, MODEL_DIR)

    # 7. Sauvegarder les scalers et config
    import joblib
    joblib.dump(scaler_X, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       MODEL_DIR, 'scaler_X.joblib'))
    joblib.dump(scaler_y, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       MODEL_DIR, 'scaler_y.joblib'))

    # Sauvegarder la config
    config_dict = {
        'FEATURES': FEATURES,
        'FORECAST_HORIZON': FORECAST_HORIZON,
        'SEQUENCE_LENGTH': SEQUENCE_LENGTH,
        'SAFETY_STOCK_RATIO': SAFETY_STOCK_RATIO
    }
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          MODEL_DIR, 'model_config.json'), 'w') as f:
        json.dump(config_dict, f, indent=2)

    print("\n" + "="*60)
    print(" [OK] ENTRAÎNEMENT TERMINÉ!")
    print("="*60)

    # Exemple de calcul de commande
    sample = y_pred[0]
    stock_actuel = 50
    order = calculate_order_quantity(sample, stock_actuel)

    print(f"\n[EXEMPLE] Ventes prédites (7j): {order['predicted_sales']:.0f}")
    print(f"[EXEMPLE] Stock actuel: {order['current_stock']}")
    print(f"[EXEMPLE] Stock de sécurité: {order['safety_stock']:.0f}")
    print(f"[EXEMPLE] À commander: {order['quantity_to_order']:.0f} unités")


if __name__ == "__main__":
    main()
