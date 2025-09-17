# Real-Time Stock Monitoring Dashboard (CLI)

A minimal, production-ready **Python CLI** that fetches **real-time (intraday)** stock data
using the **Alpha Vantage REST API**, parses JSON responses, and displays a refreshing terminal
dashboard for user-selected tickers.

> Designed to demonstrate **Technical Product Management** skills: writing clear requirements,
API integration, handling rate limits/retries, measuring latency, and structuring a modular codebase.

---

## ✨ Features
- Track multiple tickers (e.g., `AAPL,MSFT,GOOGL`)
- Periodic refresh (default 60s)
- Graceful **rate-limit** handling for Alpha Vantage (5 calls/min on free tier)
- Network **retry** logic with backoff
- Clean, modular architecture
- Unit tests for JSON parsing
- .env support for secrets

---

## 🧰 Tech Stack
- Python 3.9+
- `requests` for HTTP
- `python-dotenv` for env vars
- `tabulate` for a clean table UI
- `pydantic` for safe parsing (optional but included)

---

## 🚀 Quickstart

1) **Clone or unzip**
```bash
# if you've downloaded the zip:
unzip stock-monitor-dashboard.zip && cd stock-monitor-dashboard
```

2) **Create a virtualenv + install deps**
```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

3) **Configure your API key**
```bash
cp .env.example .env
# edit .env and set ALPHAVANTAGE_API_KEY=your_key_here
```

4) **Run the CLI**
```bash
python -m stockdash.dashboard --tickers AAPL,MSFT,GOOGL --interval 60
```

5) **Run tests**
```bash
pytest -q
```

---

## 🧪 Sample Output

```
+--------+----------+----------+----------+---------+-----------+
| Ticker |   Price  |  Open    |  High    |  Low    |  Volume   |
+--------+----------+----------+----------+---------+-----------+
|  AAPL  | 172.3400 | 171.9000 | 173.0000 | 171.50 |   5123456 |
|  MSFT  | 321.7800 | 320.5000 | 323.1200 | 319.80 |   3245678 |
+--------+----------+----------+----------+---------+-----------+
Last refresh: 2025-09-17 15:46:00  |  API latency: 0.82s  |  Batch 1/2
```

---

## 🧩 Design Notes (for interviews)
- **Requirements → Implementation**: User story → API call → JSON parse → render.
- **Reliability**: Retries with exponential backoff, explicit handling of missing fields.
- **Scalability**: Batch tickers to respect Alpha Vantage limits (5 calls/min free tier).
- **Observability**: Prints request latency and the last-refreshed timestamp.
- **Extensibility**: Swap CLI for a web UI later without changing core modules.

---

## 🔐 Environment

`.env`:
```
ALPHAVANTAGE_API_KEY=YOUR_KEY
```

---

## 🧱 Project Structure
```
stock-monitor-dashboard/
├─ src/
│  └─ stockdash/
│     ├─ __init__.py
│     ├─ config.py
│     ├─ api.py
│     ├─ models.py
│     ├─ dashboard.py
│     └─ mock_data.json
├─ tests/
│  └─ test_parsing.py
├─ scripts/
│  └─ run.sh
├─ .env.example
├─ requirements.txt
├─ pyproject.toml
└─ README.md
```

---

## 📦 Packaging / Running as Module
We include a `pyproject.toml` so you can run `python -m stockdash.dashboard` directly.

---

## ❓ FAQ
**Q: I’m hitting rate limits.**
A: Reduce tickers or increase `--interval`. The free tier allows ~5 requests/min.

**Q: Can I show % change?**
A: Yes—extend `models.py` to compute from last close vs current.

**Q: How do I switch to a web UI?**
A: Keep `api.py` and `models.py` as-is; build a FastAPI or Streamlit front-end that imports them.
