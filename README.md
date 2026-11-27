# FinSight

**Financial market trend analysis, prediction and live monitoring in one system.**

FinSight pulls stock market data, analyses it with technical indicators, predicts next-day price and direction with machine learning, streams live prices over MQTT, and presents everything through an R Shiny dashboard and a browser-based web app.

> For education and research only. Nothing here is financial advice.

---

## Features

- **Technical analysis dashboard:** candlestick charts with SMA 20/50/200, EMA, RSI (14), MACD, volume, multi-stock comparison and a searchable data table.
- **Price prediction (LSTM):** a two-layer LSTM trained on 60-day price windows that forecasts the next closing price.
- **Direction signal (Random Forest):** a 200-tree classifier on 15 engineered features that outputs BUY or SELL with a confidence score.
- **Live streaming (MQTT):** a publisher broadcasts prices every 5 seconds to a broker, and independent subscribers handle display, threshold alerts, and a REST bridge.
- **Optional hardware output:** a Raspberry Pi can blink a green or red LED on price moves.
- **Web app (HTML/CSS/JS):** a responsive dark-theme dashboard with live charts, ML signals and the IoT feed, all in the browser.

---

## Architecture

```
                    Yahoo Finance
                          |
      +-------------------+-------------------+
      |                   |                   |
 R Shiny app        ML pipeline          IoT publisher
 (analysis)       (train + serve)        (every 5 s)
                          |                   |
                   Flask ML API          MQTT broker
                      :5000                   |
                          |         +---------+-------+
                          |         |                 |
                          |     Terminal        Flask IoT API
                          |     dashboard          :5001
                          |                            |
                          |                            |
                          +----------+---------+-------+
                                     |
                                Web dashboard
```

The two Flask APIs are the integration layer. Any client that can make an HTTP request can consume predictions and live prices.

---

## Tech Stack

| Area | Technologies |
|---|---|
| Analytics dashboard | R, Shiny, shinydashboard, quantmod, TTR, plotly, DT |
| Machine learning | Python, TensorFlow/Keras, scikit-learn, pandas, NumPy |
| APIs | Flask, Flask-CORS |
| IoT streaming | MQTT (paho-mqtt), HiveMQ public broker |
| Web front end | HTML5, CSS3, JavaScript, Chart.js |
| Data source | Yahoo Finance (via quantmod and yfinance) |

---

## Project Structure

```
FinSight/
├── r-dashboard/
│   └── app.R                   # Shiny app
├── ml/
│   ├── data_prep.py            # download data, engineer 15 features
│   ├── train_lstm.py           # LSTM price model
│   ├── train_rf.py             # Random Forest direction model
│   ├── api.py                  # Flask ML API (port 5000)
│   ├── models/                 # saved .h5 / .pkl files (generated)
│   └── data/                   # cached CSV (generated)
├── iot/
│   ├── publisher.py            # publishes live prices to MQTT
│   ├── subscriber_dash.py      # live terminal feed
│   ├── subscriber_alert.py     # threshold alerts
│   ├── iot_api.py              # Flask IoT API (port 5001)
├── web/
│   ├── index.html              # main dashboard
│   ├── css/style.css
│   ├── js/                     # api.js, charts.js, alerts.js, app.js
│   └── pages/                  # prediction.html, iot.html, about.html
└── README.md
```

