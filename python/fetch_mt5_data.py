"""
Fetch real historical OHLCV bars directly from a running MetaTrader 5 (MT5) terminal.
Supports automatic broker symbol suffix detection (e.g. XAUUSD, XAUUSDm, XAUUSD.a, GOLD).

Prerequisite:
    pip install MetaTrader5
Usage:
    1. Open MetaTrader 5 and sign in to your broker/demo account.
    2. Run: python python/fetch_mt5_data.py
"""

from __future__ import annotations

import csv
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    import MetaTrader5 as mt5
except ImportError as exc:
    raise SystemExit(
        "MetaTrader5 package is not installed. Run: pip install MetaTrader5"
    ) from exc

TARGET_PAIRS = {
    "XAUUSD": ["XAUUSD", "GOLD"],
    "EURUSD": ["EURUSD"],
    "GBPUSD": ["GBPUSD"],
    "USDJPY": ["USDJPY"],
}


def resolve_symbol(candidates: list[str]) -> str | None:
    all_syms = mt5.symbols_get()
    if not all_syms:
        return None
    names = [s.name for s in all_syms]
    for base in candidates:
        if base in names:
            return base
        for n in names:
            if n.upper().startswith(base):
                return n
    return None


def export_mt5_bars(bars_count: int = 800) -> None:
    if not mt5.initialize():
        raise SystemExit(f"MT5 initialize() failed: {mt5.last_error()}")

    data_dir = Path(__file__).resolve().parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    try:
        for clean_name, candidates in TARGET_PAIRS.items():
            sym = resolve_symbol(candidates)
            if not sym:
                print(f"[SKIP] Could not find symbol for {clean_name} in MT5 Market Watch.")
                continue

            mt5.symbol_select(sym, True)
            utc_to = datetime.now(timezone.utc)
            utc_from = utc_to - timedelta(days=1200)
            rates = mt5.copy_rates_range(sym, mt5.TIMEFRAME_D1, utc_from, utc_to)
            if rates is None or len(rates) < 100:
                time.sleep(1.0)
                rates = mt5.copy_rates_range(sym, mt5.TIMEFRAME_D1, utc_from, utc_to)
            if rates is None or len(rates) == 0:
                print(f"[WARN] No D1 rates returned for {sym}")
                continue
            rates = rates[-bars_count:]

            out_path = data_dir / f"{clean_name}_1D.csv"
            with out_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f, fieldnames=["date", "open", "high", "low", "close", "volume"]
                )
                writer.writeheader()
                for r in rates:
                    dt = datetime.fromtimestamp(int(r["time"]), tz=timezone.utc).strftime("%Y-%m-%d")
                    writer.writerow(
                        {
                            "date": dt,
                            "open": r["open"],
                            "high": r["high"],
                            "low": r["low"],
                            "close": r["close"],
                            "volume": int(r["tick_volume"]),
                        }
                    )
            print(f"Exported {len(rates)} REAL MT5 D1 bars for {sym} -> {out_path.name}")
    finally:
        mt5.shutdown()


if __name__ == "__main__":
    export_mt5_bars()
