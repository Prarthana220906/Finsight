from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np, pandas as pd, yfinance as yf, joblib
from tensorflow.keras.models import load_model
from sklearn.preprocessing import MinMaxScaler
from data_prep import add_features
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Load both models once at startup
lstm_model = load_model('models/lstm_best.h5')
rf_model   = joblib.load('models/rf_model.pkl')
rf_scaler  = joblib.load('models/rf_scaler.pkl')

FEATURE_COLS = ['Returns','Log_Returns','HL_Ratio','OC_Ratio','SMA_5','SMA_20',
                'EMA_12','EMA_26','Price_SMA_Ratio','RSI','MACD','MACD_Signal',
                'MACD_Hist','BB_Width','Vol_Ratio']



@app.route('/')
def home():
    return jsonify({"status": "running", "usage": "/predict?symbol=AAPL"})


@app.route('/predict')
def predict():
    ticker = request.args.get('symbol', 'AAPL').upper()
    try:
        # Download data WITHOUT deep nested column groups
        df = yf.download(ticker, period="90d", auto_adjust=True).dropna()
        
        if df.empty or len(df) < 60:
            return jsonify({"error": "Not enough data"}), 400

        # CRITICAL FIX: Strip MultiIndex columns immediately if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Force structural flattening to ensure clean 1D Series access
        close_values = df['Close'].squeeze()
        
        # LSTM: predict next day's price
        sc      = MinMaxScaler()
        scaled  = sc.fit_transform(df['Close'].values.reshape(-1, 1))
        seq     = scaled[-60:].reshape(1, 60, 1)
        lstm_p  = float(sc.inverse_transform(lstm_model.predict(seq, verbose=0))[0][0])

        # RF: BUY or SELL signal
        df_f    = add_features(df)
        latest  = rf_scaler.transform(df_f[FEATURE_COLS].iloc[-1:].values)
        signal  = "BUY" if rf_model.predict(latest)[0] == 1 else "SELL"
        conf    = round(float(rf_model.predict_proba(latest).max() * 100), 1)


        cur_price = round(float(df['Close'].iloc[-1]), 2)
        return jsonify({
            "symbol":          ticker,
            "current_price":   cur_price,
            "lstm_prediction": round(lstm_p, 2),
            "pct_change":      round((lstm_p - cur_price) / cur_price * 100, 2),
            "rf_signal":       signal,
            "rf_confidence":   conf,
            "timestamp":       datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)