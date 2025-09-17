from __future__ import annotations
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, ValidationError

class Quote(BaseModel):
    ticker: str = Field(..., alias="symbol")
    price: float
    open: float
    high: float
    low: float
    volume: int
    ts: str  # timestamp string

def parse_intraday_json(ticker: str, payload: Dict[str, Any]) -> Optional[Quote]:
    # Alpha Vantage format: "Time Series (1min)" with latest timestamp key
    series_key = next((k for k in payload.keys() if "Time Series" in k), None)
    if not series_key:
        return None
    series = payload.get(series_key, {})
    if not series:
        return None
    # latest point by max timestamp key
    latest_ts = sorted(series.keys())[-1]
    point = series[latest_ts]
    try:
        q = Quote(
            symbol=ticker,
            price=float(point.get("4. close", point.get("1. open", "0"))),
            open=float(point.get("1. open", "0")),
            high=float(point.get("2. high", "0")),
            low=float(point.get("3. low", "0")),
            volume=int(float(point.get("5. volume", "0"))),
            ts=latest_ts,
        )
        return q
    except (ValueError, ValidationError):
        return None
