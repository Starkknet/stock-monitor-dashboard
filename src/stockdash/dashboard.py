from __future__ import annotations
import argparse
import time
from typing import List
from tabulate import tabulate
from .api import batch_fetch, APIError
from .models import parse_intraday_json, Quote

def render_table(quotes: List[Quote], batch_ix: int, batches: int, avg_latency: float) -> str:
    headers = ["Ticker", "Price", "Open", "High", "Low", "Volume", "Last TS"]
    rows = []
    for q in quotes:
        rows.append([q.ticker, f"{q.price:.4f}", f"{q.open:.4f}", f"{q.high:.4f}", f"{q.low:.4f}", f"{q.volume:,}", q.ts])
    table = tabulate(rows, headers=headers, tablefmt="github")
    meta = f"Batch {batch_ix}/{batches} | Avg API latency: {avg_latency:.2f}s | {time.strftime('%Y-%m-%d %H:%M:%S')}"
    return table + "\n" + meta

def chunks(lst: List[str], size: int) -> List[List[str]]:
    return [lst[i:i+size] for i in range(0, len(lst), size)]

def main():
    p = argparse.ArgumentParser(description="Real-Time Stock Monitoring Dashboard (CLI)")
    p.add_argument("--tickers", required=True, help="Comma-separated tickers, e.g., AAPL,MSFT,GOOGL")
    p.add_argument("--interval", default="1min", help="Alpha Vantage intraday interval (1min,5min,15min,30min,60min)")
    p.add_argument("--refresh", "--interval-seconds", dest="refresh", type=int, default=60, help="Refresh interval in seconds (default 60)")
    args = p.parse_args()

    tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
    if not tickers:
        raise SystemExit("No tickers provided.")

    # Alpha Vantage free tier ~5 calls/min -> group by 5
    groups = chunks(tickers, 5)

    try:
        while True:
            for i, group in enumerate(groups, start=1):
                results = batch_fetch(group, interval=args.interval)
                quotes: List[Quote] = []
                latencies = []
                for sym, payload, latency in results:
                    q = parse_intraday_json(sym, payload)
                    if q:
                        quotes.append(q)
                    latencies.append(latency)
                avg_latency = sum(latencies)/len(latencies) if latencies else 0.0
                print("\033c", end="")  # clear screen
                print(render_table(quotes, batch_ix=i, batches=len(groups), avg_latency=avg_latency))
            time.sleep(args.refresh)
    except APIError as e:
        print(f"API Error: {e}")
    except KeyboardInterrupt:
        print("\nExiting dashboard...")

if __name__ == "__main__":
    main()
