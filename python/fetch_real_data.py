"""
Fetch real historical daily OHLCV market data via Stooq public CSV endpoint
(no API key, no rate limits) for XAU/USD (Spot Gold), EUR/USD, GBP/USD, and USD/JPY.
Used by the daily GitHub Actions workflow to keep data/ fresh automatically.
"""

from __future__ import annotations

import csv
import io
import urllib.request
from pathlib import Path

SYMBOLS = {
    "XAUUSD_1D.csv": ("xauusd", 2),
    "EURUSD_1D.csv": ("eurusd", 5),
    "GBPUSD_1D.csv": ("gbpusd", 5),
    "USDJPY_1D.csv": ("usdjpy", 3),
}


def fetch_all(max_bars: int = 800) -> None:
    data_dir = Path(__file__).resolve().parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    for fname, (code, dec) in SYMBOLS.items():
        url = f"https://stooq.com/q/d/l/?s={code}&i=d"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            text = resp.read().decode("utf-8", errors="replace")

        reader = csv.DictReader(io.StringIO(text))
        rows = []
        for r in reader:
            if not r.get("Date") or not r.get("Close"):
                continue
            try:
                rows.append(
                    {
                        "date": r["Date"].strip(),
                        "open": round(float(r["Open"]), dec),
                        "high": round(float(r["High"]), dec),
                        "low": round(float(r["Low"]), dec),
                        "close": round(float(r["Close"]), dec),
                        "volume": int(float(r.get("Volume") or 0)),
                    }
                )
            except ValueError:
                continue

        if not rows:
            print(f"[WARN] No rows parsed for {code}")
            continue

        rows = rows[-max_bars:]
        out_path = data_dir / fname
        with out_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["date", "open", "high", "low", "close", "volume"])
            writer.writeheader()
            writer.writerows(rows)

        print(f"Saved {len(rows)} REAL bars for {code.upper()} -> {out_path.name} ({rows[0]['date']} .. {rows[-1]['date']})")


if __name__ == "__main__":
    fetch_all()
