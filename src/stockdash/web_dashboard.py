import time
import streamlit as st
from stockdash.api import batch_fetch
from stockdash.models import parse_intraday_json

st.set_page_config(page_title="Stock Monitor Dashboard", layout="wide")
st.title("📊 Real-Time Stock Monitoring Dashboard")

tickers = st.text_input("Enter tickers (comma-separated)", "AAPL,MSFT,GOOGL")
interval = st.selectbox("Interval", ["1min", "5min", "15min", "30min", "60min"])
refresh = st.slider("Refresh every (seconds)", 30, 300, 60)

if st.button("Start Monitoring"):
    symbols = [t.strip().upper() for t in tickers.split(",") if t.strip()]
    placeholder = st.empty()

    while True:
        results = batch_fetch(symbols, interval=interval)
        rows = []
        latencies = []
        for sym, payload, latency in results:
            q = parse_intraday_json(sym, payload)
            if q:
                rows.append({
                    "Ticker": q.ticker,
                    "Price": q.price,
                    "Open": q.open,
                    "High": q.high,
                    "Low": q.low,
                    "Volume": q.volume,
                    "Last TS": q.ts
                })
            latencies.append(latency)

        avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
        placeholder.write(f"⏱ Avg API latency: {avg_latency:.2f}s — Last updated: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        placeholder.dataframe(rows, use_container_width=True)

        time.sleep(refresh)
