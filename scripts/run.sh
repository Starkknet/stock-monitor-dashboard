#!/usr/bin/env bash
set -euo pipefail
python -m stockdash.dashboard --tickers AAPL,MSFT,GOOGL --interval 60
