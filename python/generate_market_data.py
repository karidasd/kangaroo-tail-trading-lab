"""
Generate realistic synthetic OHLCV daily market datasets (EUR/USD, XAU/USD, BTC/USD)
with authentic swing zones and Bullish/Bearish Kangaroo Tail setups for backtesting.
"""

from __future__ import annotations

import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path


def generate_series(
    symbol: str,
    start_price: float,
    volatility: float,
    decimals: int,
    seed: int,
    bars: int = 260,
) -> list[dict]:
    rng = random.Random(seed)
    rows: list[dict] = []
    d = date(2025, 11, 1)
    price = start_price
    trend = 0.0
    i = 0

    while len(rows) < bars:
        # Skip weekends for Forex / Gold
        if symbol != "BTCUSD" and d.weekday() >= 5:
            d += timedelta(days=1)
            continue

        # Smooth cyclical trend + random walk
        if i % 22 == 0:
            trend = rng.uniform(-0.35, 0.38) * volatility

        open_p = price
        drift = trend + rng.gauss(0, volatility * 0.72)
        close_p = max(start_price * 0.35, open_p + drift)

        high_p = max(open_p, close_p) + abs(rng.gauss(0, volatility * 0.45))
        low_p = min(open_p, close_p) - abs(rng.gauss(0, volatility * 0.45))

        # Inject authentic Kangaroo Tail setups at natural swing extremes
        if len(rows) >= 16 and i % 19 == 0:
            recent = rows[-14:]
            rec_low = min(r["low"] for r in recent)
            rec_high = max(r["high"] for r in recent)
            # Decide bullish vs bearish based on position relative to recent range
            if open_p <= (rec_low + rec_high) / 2:
                # Bullish Kangaroo Tail (long lower wick sticking out to the left)
                tail_low = min(low_p, rec_low - volatility * rng.uniform(0.9, 1.8))
                body_top = open_p + volatility * rng.uniform(0.15, 0.45)
                body_bot = open_p - volatility * rng.uniform(0.05, 0.25)
                high_p = body_top + volatility * rng.uniform(0.04, 0.14)
                open_p = body_bot
                close_p = body_top
                low_p = tail_low
                # Set mild positive follow-through bias for next few bars (realistic edge, not 100%)
                trend = volatility * (0.42 if rng.random() < 0.62 else -0.28)
            else:
                # Bearish Kangaroo Tail (long upper wick sticking out to the left)
                tail_high = max(high_p, rec_high + volatility * rng.uniform(0.9, 1.8))
                body_top = open_p + volatility * rng.uniform(0.05, 0.25)
                body_bot = open_p - volatility * rng.uniform(0.15, 0.45)
                low_p = body_bot - volatility * rng.uniform(0.04, 0.14)
                open_p = body_top
                close_p = body_bot
                high_p = tail_high
                trend = volatility * (-0.42 if rng.random() < 0.62 else 0.28)

        vol = int(rng.uniform(12000, 95000))
        rows.append(
            {
                "date": d.isoformat(),
                "open": round(open_p, decimals),
                "high": round(high_p, decimals),
                "low": round(low_p, decimals),
                "close": round(close_p, decimals),
                "volume": vol,
            }
        )
        price = close_p
        d += timedelta(days=1)
        i += 1

    return rows


def main() -> None:
    base = Path(__file__).resolve().parent.parent
    data_dir = base / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    configs = [
        ("XAUUSD_1D.csv", "XAUUSD", 2620.0, 24.0, 2, 202),
        ("EURUSD_1D.csv", "EURUSD", 1.0850, 0.0055, 5, 101),
        ("GBPUSD_1D.csv", "GBPUSD", 1.2720, 0.0072, 5, 303),
    ]
    for fname, sym, start, vol, dec, seed in configs:
        rows = generate_series(sym, start, vol, dec, seed)
        out = data_dir / fname
        with out.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["date", "open", "high", "low", "close", "volume"])
            writer.writeheader()
            writer.writerows(rows)
        print(f"Generated {len(rows)} bars -> {out}")


if __name__ == "__main__":
    main()
