"""
Fetch real historical daily OHLCV market data via yfinance (with polite delay)
for automated GitHub Actions daily refresh. Only overwrites a CSV if valid data is returned.
"""

from __future__ import annotations

import csv
import time
from pathlib import Path

try:
    import yfinance as yf
except ImportError as exc:
    raise SystemExit("yfinance not installed. Run: pip install yfinance") from exc

SYMBOLS = {
    "XAUUSD_1D.csv": ("GC=F", 2),
    "EURUSD_1D.csv": ("EURUSD=X", 5),
    "GBPUSD_1D.csv": ("GBPUSD=X", 5),
    "USDJPY_1D.csv": ("USDJPY=X", 3),
}


def fetch_all(period: str = "3y") -> None:
    data_dir = Path(__file__).resolve().parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    for fname, (ticker, dec) in SYMBOLS.items():
        try:
            df = yf.download(ticker, period=period, interval="1d", progress=False, auto_adjust=False)
        except Exception as err:
            print(f"[WARN] Failed {ticker}: {err}")
            continue

        if df is None or df.empty or len(df) < 100:
            print(f"[WARN] Insufficient data for {ticker}; keeping existing {fname}")
            time.sleep(2)
            continue

        if hasattr(df.columns, "levels"):
            df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]

        rows = []
        for idx, row in df.iterrows():
            o, h, l, c = row["Open"], row["High"], row["Low"], row["Close"]
            v = row.get("Volume", 0)
            if any(x != x for x in (o, h, l, c)):
                continue
            rows.append(
                {
                    "date": idx.strftime("%Y-%m-%d"),
                    "open": round(float(o), dec),
                    "high": round(float(h), dec),
                    "low": round(float(l), dec),
                    "close": round(float(c), dec),
                    "volume": int(float(v)) if v == v else 0,
                }
            )

        if len(rows) >= 100:
            out_path = data_dir / fname
            with out_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=["date", "open", "high", "low", "close", "volume"])
                writer.writeheader()
                writer.writerows(rows[-800:])
            print(f"Updated {fname}: {len(rows[-800:])} bars ({rows[-800:][0]['date']} .. {rows[-1]['date']})")
        time.sleep(2)


if __name__ == "__main__":
    fetch_all()
