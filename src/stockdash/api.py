from __future__ import annotations
import time
import random
import requests
from typing import Dict, Any, List, Tuple
from .config import get_settings

class APIError(Exception):
    pass

def _request_with_retry(url: str, params: Dict[str, str], retries: int = 3, backoff: float = 0.75) -> Tuple[Dict[str, Any], float]:
    last_err = None
    for attempt in range(retries):
        t0 = time.perf_counter()
        try:
            resp = requests.get(url, params=params, timeout=15)
            latency = time.perf_counter() - t0
            if resp.status_code != 200:
                last_err = APIError(f"HTTP {resp.status_code}: {resp.text[:200]}")
            else:
                data = resp.json()
                # Alpha Vantage returns a "Note" when rate-limited
                if "Note" in data or "Information" in data:
                    last_err = APIError(data.get("Note") or data.get("Information"))
                elif "Error Message" in data:
                    last_err = APIError(data["Error Message"])
                else:
                    return data, latency
        except Exception as e:
            last_err = e
        # backoff with jitter
        sleep_s = (backoff * (2 ** attempt)) + random.uniform(0, 0.25)
        time.sleep(sleep_s)
    raise APIError(f"Request failed after {retries} retries: {last_err}")

def fetch_intraday(symbol: str, interval: str = "1min") -> Tuple[Dict[str, Any], float]:
    """
    Fetch intraday time series for a symbol. Returns (json, latency_seconds).
    """
    settings = get_settings()
    params = {
        "function": "TIME_SERIES_INTRADAY",
        "symbol": symbol,
        "interval": interval,
        "apikey": settings.api_key,
        "outputsize": "compact",
        "datatype": "json",
    }
    return _request_with_retry(settings.base_url, params)

def batch_fetch(symbols: List[str], interval: str = "1min") -> List[Tuple[str, Dict[str, Any], float]]:
    """
    Fetch symbols in batches to respect 5 calls/min.
    Returns list of (symbol, json, latency).
    """
    results = []
    settings = get_settings()
    calls_this_min = 0
    window_start = time.time()
    for sym in symbols:
        now = time.time()
        # reset window every 60s
        if now - window_start >= 60:
            window_start = now
            calls_this_min = 0
        if calls_this_min >= settings.max_calls_per_min:
            # sleep until next minute window
            to_sleep = max(0.0, 60 - (now - window_start))
            time.sleep(to_sleep)
            window_start = time.time()
            calls_this_min = 0
        data, latency = fetch_intraday(sym, interval=interval)
        results.append((sym, data, latency))
        calls_this_min += 1
    return results
