from stockdash.models import parse_intraday_json

def test_parse_intraday_json():
    payload = {
        "Time Series (1min)": {
            "2025-09-17 15:45:00": {
                "1. open": "172.3400",
                "2. high": "173.0000",
                "3. low": "171.5000",
                "4. close": "172.7800",
                "5. volume": "5123456"
            }
        }
    }
    q = parse_intraday_json("AAPL", payload)
    assert q is not None
    assert q.ticker == "AAPL"
    assert q.price == 172.78
    assert q.volume == 5123456
