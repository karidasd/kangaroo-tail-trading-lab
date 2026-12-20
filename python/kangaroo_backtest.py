"""
Kangaroo Tail Candlestick Detector & Backtester (Zero-Dependency Python)
------------------------------------------------------------------------
Synchronized 1:1 with the web app (index.html) and TradingView Pine Script v5:
  1. Tail ratio >= 62% of full candle range
  2. Body ratio <= 35% of full candle range
  3. Open & Close located in the top 1/3 (Bullish) or bottom 1/3 (Bearish)
  4. "Room to the Left": tail extreme breaks below/above the last N candles (default 8)
  5. Optional ATR(14) volatility filter (candle range >= 0.8 * ATR14)
  6. Optional EMA 50 trend filter
  7. No overlapping positions (only 1 open trade at a time per instrument)

Usage:
    python python/kangaroo_backtest.py data/XAUUSD_1D.csv
"""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class BacktestConfig:
    min_tail_pct: float = 0.62
    max_body_pct: float = 0.35
    room_left_bars: int = 8
    rr_ratio: float = 2.0
    risk_pct: float = 0.01
    initial_balance: float = 10_000.0
    use_atr_filter: bool = True
    atr_period: int = 14
    use_ema_filter: bool = False
    ema_period: int = 50


def compute_ema(closes: list[float], period: int) -> list[float]:
    if not closes:
        return []
    k = 2.0 / (period + 1)
    ema = [closes[0]]
    for c in closes[1:]:
        ema.append(c * k + ema[-1] * (1.0 - k))
    return ema


def compute_atr(bars: list[dict], period: int = 14) -> list[float]:
    tr: list[float] = []
    for i, b in enumerate(bars):
        if i == 0:
            tr.append(b["high"] - b["low"])
        else:
            prev_c = bars[i - 1]["close"]
            tr.append(max(b["high"] - b["low"], abs(b["high"] - prev_c), abs(b["low"] - prev_c)))
    atr: list[float] = []
    for i in range(len(tr)):
        start = max(0, i - period + 1)
        window = tr[start : i + 1]
        atr.append(sum(window) / len(window))
    return atr


def detect_kangaroo_tails(bars: list[dict], cfg: BacktestConfig) -> list[dict]:
    closes = [b["close"] for b in bars]
    ema = compute_ema(closes, cfg.ema_period)
    atr = compute_atr(bars, cfg.atr_period)
    signals: list[dict] = []

    for i in range(max(1, cfg.room_left_bars), len(bars) - 1):
        b = bars[i]
        rng = b["high"] - b["low"]
        if rng <= 0:
            continue
        if cfg.use_atr_filter and rng < atr[i] * 0.8:
            continue

        body = abs(b["close"] - b["open"])
        if body / rng > cfg.max_body_pct:
            continue

        upper_wick = b["high"] - max(b["open"], b["close"])
        lower_wick = min(b["open"], b["close"]) - b["low"]

        window = bars[i - cfg.room_left_bars : i]
        min_left = min(w["low"] for w in window)
        max_left = max(w["high"] for w in window)

        top_third = b["low"] + rng * (2.0 / 3.0)
        bot_third = b["low"] + rng * (1.0 / 3.0)

        if (
            lower_wick / rng >= cfg.min_tail_pct
            and min(b["open"], b["close"]) >= top_third * 0.9999
            and b["low"] < min_left
        ):
            if not cfg.use_ema_filter or b["close"] >= ema[i]:
                signals.append(
                    {
                        "index": i,
                        "date": b["date"],
                        "direction": "BULLISH",
                        "entry": b["high"],
                        "sl": b["low"],
                        "tp": b["high"] + rng * cfg.rr_ratio,
                        "tail_pct": round(lower_wick / rng * 100, 1),
                    }
                )
        elif (
            upper_wick / rng >= cfg.min_tail_pct
            and max(b["open"], b["close"]) <= bot_third * 1.0001
            and b["high"] > max_left
        ):
            if not cfg.use_ema_filter or b["close"] <= ema[i]:
                signals.append(
                    {
                        "index": i,
                        "date": b["date"],
                        "direction": "BEARISH",
                        "entry": b["low"],
                        "sl": b["high"],
                        "tp": b["low"] - rng * cfg.rr_ratio,
                        "tail_pct": round(upper_wick / rng * 100, 1),
                    }
                )

    return signals


def run_backtest(bars: list[dict], cfg: BacktestConfig) -> dict:
    signals = detect_kangaroo_tails(bars, cfg)
    balance = cfg.initial_balance
    peak = balance
    max_dd = 0.0
    trades = []
    wins = 0
    gross_win = 0.0
    gross_loss = 0.0
    last_exit_idx = -1  # Prevent overlapping positions

    for sig in signals:
        idx = sig["index"]
        if idx <= last_exit_idx or idx + 1 >= len(bars):
            continue

        nxt = bars[idx + 1]
        triggered = (
            nxt["high"] >= sig["entry"]
            if sig["direction"] == "BULLISH"
            else nxt["low"] <= sig["entry"]
        )
        if not triggered:
            continue

        risk_amt = balance * cfg.risk_pct
        outcome = "OPEN"
        exit_idx = len(bars) - 1
        pnl = 0.0
        r_mult = 0.0

        for j in range(idx + 1, len(bars)):
            c = bars[j]
            if sig["direction"] == "BULLISH":
                if c["low"] <= sig["sl"]:
                    outcome, exit_idx, pnl, r_mult = "LOSS", j, -risk_amt, -1.0
                    break
                if c["high"] >= sig["tp"]:
                    outcome, exit_idx, pnl, r_mult = "WIN", j, risk_amt * cfg.rr_ratio, cfg.rr_ratio
                    break
            else:
                if c["high"] >= sig["sl"]:
                    outcome, exit_idx, pnl, r_mult = "LOSS", j, -risk_amt, -1.0
                    break
                if c["low"] <= sig["tp"]:
                    outcome, exit_idx, pnl, r_mult = "WIN", j, risk_amt * cfg.rr_ratio, cfg.rr_ratio
                    break

        if outcome == "OPEN":
            continue

        last_exit_idx = exit_idx
        balance += pnl
        peak = max(peak, balance)
        dd = (peak - balance) / peak * 100.0 if peak > 0 else 0.0
        max_dd = max(max_dd, dd)

        if outcome == "WIN":
            wins += 1
            gross_win += pnl
        else:
            gross_loss += abs(pnl)

        trades.append(
            {
                **sig,
                "exit_date": bars[exit_idx]["date"],
                "outcome": outcome,
                "r_multiple": r_mult,
                "pnl": round(pnl, 2),
                "balance_after": round(balance, 2),
            }
        )

    n = len(trades)
    win_rate = (wins / n * 100.0) if n else 0.0
    pf = (gross_win / gross_loss) if gross_loss > 0 else (99.0 if gross_win > 0 else 0.0)
    net_ret = (balance - cfg.initial_balance) / cfg.initial_balance * 100.0
    expectancy_r = (sum(t["r_multiple"] for t in trades) / n) if n else 0.0

    return {
        "signals_detected": len(signals),
        "trades_closed": n,
        "win_rate_pct": round(win_rate, 1),
        "profit_factor": round(pf, 2),
        "net_return_pct": round(net_ret, 2),
        "max_drawdown_pct": round(max_dd, 2),
        "expectancy_r": round(expectancy_r, 2),
        "final_balance": round(balance, 2),
        "trades": trades,
    }


def load_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return [
            {
                "date": r["date"],
                "open": float(r["open"]),
                "high": float(r["high"]),
                "low": float(r["low"]),
                "close": float(r["close"]),
                "volume": float(r.get("volume", 0)),
            }
            for r in csv.DictReader(f)
        ]


def main() -> None:
    base = Path(__file__).resolve().parent.parent
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else base / "data" / "XAUUSD_1D.csv"
    bars = load_csv(csv_path)
    res = run_backtest(bars, BacktestConfig())

    print(f"\n=== KANGAROO TAIL BACKTEST: {csv_path.name} ({len(bars)} bars) ===")
    print(f"Signals detected : {res['signals_detected']}")
    print(f"Closed trades    : {res['trades_closed']}")
    print(f"Win Rate         : {res['win_rate_pct']}%")
    print(f"Profit Factor    : {res['profit_factor']}")
    print(f"Expectancy       : {res['expectancy_r']} R")
    print(f"Net Return       : {res['net_return_pct']}%")
    print(f"Max Drawdown     : -{res['max_drawdown_pct']}%")
    print(f"Final Balance    : ${res['final_balance']:,.2f}\n")


if __name__ == "__main__":
    main()
