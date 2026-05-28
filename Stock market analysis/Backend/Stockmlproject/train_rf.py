
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, roc_auc_score
import os
from data_prep import add_features

os.makedirs("models", exist_ok=True)

# 1. Load + engineer features
df_raw = pd.read_csv("data/stock_data.csv", index_col=0, parse_dates=True)
df     = add_features(df_raw)

FEATURE_COLS = [
    'Returns', 'Log_Returns', 'HL_Ratio', 'OC_Ratio',
    'SMA_5', 'SMA_20', 'EMA_12', 'EMA_26', 'Price_SMA_Ratio',
    'RSI', 'MACD', 'MACD_Signal', 'MACD_Hist', 'BB_Width', 'Vol_Ratio'
]
X = df[FEATURE_COLS].values
y = df['Target'].values

# 2. Chronological split
split     = int(len(X) * 0.8)
X_train, X_test = X[:split], X[split:]
y_train, y_test = y[:split], y[split:]

# 3. Scale features
scaler    = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

# 4. Train
rf = RandomForestClassifier(n_estimators=200, max_depth=10,
                             min_samples_split=5, random_state=42, n_jobs=-1)
rf.fit(X_train_s, y_train)

# 5. Evaluate
y_pred = rf.predict(X_test_s)
y_prob = rf.predict_proba(X_test_s)[:, 1]
print(f"Accuracy: {accuracy_score(y_test, y_pred):.2%}  |  ROC-AUC: {roc_auc_score(y_test, y_prob):.4f}")
print(classification_report(y_test, y_pred, target_names=['SELL', 'BUY']))

# 6. Time-series cross-validation
tscv   = TimeSeriesSplit(n_splits=5)
cv_acc = cross_val_score(rf, X_train_s, y_train, cv=tscv, scoring='accuracy')
print(f"CV Accuracy: {cv_acc.mean():.2%} ± {cv_acc.std():.2%}")

# 7. Feature importance plot
imps = pd.Series(rf.feature_importances_, index=FEATURE_COLS).sort_values(ascending=True)
imps.plot(kind='barh', figsize=(8, 6), color='steelblue', title='Feature Importances')
plt.tight_layout(); plt.savefig('rf_feature_importance.png', dpi=120); plt.show()

# 8. Confusion matrix
cm = confusion_matrix(y_test, y_pred)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['SELL','BUY'], yticklabels=['SELL','BUY'])
plt.title('Confusion Matrix'); plt.tight_layout()
plt.savefig('rf_confusion_matrix.png', dpi=120); plt.show()

# 9. Save
joblib.dump(rf,     'models/rf_model.pkl')
joblib.dump(scaler, 'models/rf_scaler.pkl')
print("Saved to models/")