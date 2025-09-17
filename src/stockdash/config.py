from __future__ import annotations
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Settings:
    api_key: str
    base_url: str = "https://www.alphavantage.co/query"
    max_calls_per_min: int = 5  # free tier constraint

def get_settings() -> Settings:
    key = os.getenv("ALPHAVANTAGE_API_KEY", "").strip()
    if not key:
        raise RuntimeError("ALPHAVANTAGE_API_KEY not set. Put it in .env or your environment.")
    return Settings(api_key=key)
