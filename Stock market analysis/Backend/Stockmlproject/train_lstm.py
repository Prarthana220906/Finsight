import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import os

os.makedirs("models", exist_ok=True)

# 1. Load data
# Load dataset
df = pd.read_csv("data/stock_data.csv")

print(df.head())
print(df.columns)

# Ensure Close column exists
if 'Close' not in df.columns:
    raise ValueError("CSV must contain 'Close' column")

# Convert to numeric
df['Close'] = pd.to_numeric(df['Close'], errors='coerce')

# Drop invalid rows
df = df.dropna(subset=['Close'])

# Extract prices
close_prices = df['Close'].values.reshape(-1, 1)

# 2. Scale to [0, 1]
scaler = MinMaxScaler(feature_range=(0, 1))
scaled = scaler.fit_transform(close_prices)

# 3. Create 60-day sequences
SEQ_LEN = 60
X, y = [], []
for i in range(SEQ_LEN, len(scaled)):
    X.append(scaled[i-SEQ_LEN:i, 0])
    y.append(scaled[i, 0])
X, y = np.array(X), np.array(y)
X = X.reshape(X.shape[0], X.shape[1], 1)

# 4. Chronological 80/20 split — NEVER random shuffle time-series!
split = int(len(X) * 0.8)
X_train, X_test = X[:split], X[split:]
y_train, y_test = y[:split], y[split:]
print(f"Train: {X_train.shape} | Test: {X_test.shape}")

# 5. Build LSTM model
model = Sequential([
    Input(shape=(SEQ_LEN, 1)),
    LSTM(64, return_sequences=True),
    Dropout(0.2),
    LSTM(64, return_sequences=False),
    Dropout(0.2),
    Dense(32, activation='relu'),
    Dense(1)
])
model.compile(optimizer='adam', loss='mean_squared_error')
model.summary()

# 6. Train with early stopping (stops if val_loss stops improving)
callbacks = [
    EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True),
    ModelCheckpoint('models/lstm_best.h5', save_best_only=True)
]
history = model.fit(X_train, y_train, epochs=50, batch_size=32,
                    validation_split=0.1, callbacks=callbacks, verbose=1)

# 7. Predict and inverse-transform back to USD prices
predictions = scaler.inverse_transform(model.predict(X_test))
actual      = scaler.inverse_transform(y_test.reshape(-1, 1))

# 8. Metrics
mae  = mean_absolute_error(actual, predictions)
rmse = np.sqrt(mean_squared_error(actual, predictions))
r2   = r2_score(actual, predictions)
print(f"\nLSTM → MAE: ${mae:.2f}  RMSE: ${rmse:.2f}  R²: {r2:.4f}")

# 9. Plot: Actual vs Predicted
plt.figure(figsize=(14, 5))
plt.plot(actual,      label='Actual Price',    color='steelblue', lw=1.5)
plt.plot(predictions, label='Predicted Price', color='tomato',    lw=1.5, alpha=0.85)
plt.title('LSTM: Actual vs Predicted Stock Price')
plt.xlabel('Trading Days'); plt.ylabel('Price (USD)'); plt.legend()
plt.tight_layout(); plt.savefig('lstm_predictions.png', dpi=120); plt.show()

# 10. Plot: Training loss curve
plt.figure(figsize=(10, 4))
plt.plot(history.history['loss'],     label='Train loss', color='steelblue')
plt.plot(history.history['val_loss'], label='Val loss',   color='tomato')
plt.title('LSTM Training Loss'); plt.legend()
plt.tight_layout(); plt.savefig('lstm_loss.png', dpi=120); plt.show()