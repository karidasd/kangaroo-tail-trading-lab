# 🦘 Kangaroo Tail Trading Lab (Forex & XAU/USD)

[![Live App](https://img.shields.io/badge/Live%20App-GitHub%20Pages-10b981?style=for-the-badge)](https://karidasd.github.io/kangaroo-tail-trading-lab/)
[![Markets](https://img.shields.io/badge/Markets-XAU%2FUSD%20%7C%20EUR%2FUSD%20%7C%20GBP%2FUSD-f59e0b?style=for-the-badge)](#)
[![Language](https://img.shields.io/badge/UI-EN%20%7C%20EL-38bdf8?style=for-the-badge)](#)

> **Interactive Price Action Quantitative Lab** for detecting, visualizing, and backtesting the classic *Naked Forex* **Kangaroo Tail** reversal candlestick pattern on **XAU/USD (Gold)** and major **Forex** pairs — with a **100% client-side web app**, **zero-dependency Python backtester**, and **Jupyter Research Notebook**.

🌐 **Live Web App:** https://karidasd.github.io/kangaroo-tail-trading-lab/  
📦 **Repository:** https://github.com/karidasd/kangaroo-tail-trading-lab

![Kangaroo Tail Trading Lab Preview](assets/preview.jpg)

---

## ✨ Key Features

1. **📈 Interactive Candlestick Chart & Auto-Detector:** Built-in daily OHLCV datasets for **XAU/USD (Gold)**, **EUR/USD**, and **GBP/USD** — plus **Upload OHLCV CSV** support for your own TradingView / MetaTrader / Yahoo Finance exports.
2. **⚙️ Live Strategy Parameter Sliders:** Tune `Min Tail %`, `Max Body %`, `Room to the Left (bars)`, `Risk:Reward Ratio`, `Risk % per Trade`, and optional `EMA 50 Trend Filter` with instant re-backtesting.
3. **📊 Quantitative Metrics & Equity Curve:** Real-time **Win Rate**, **Profit Factor**, **Expectancy (R)**, **Net Return %**, **Max Drawdown %**, interactive **Equity Curve**, and clickable **Trade Log** (click any trade to plot its exact **Entry / SL / TP** levels on the chart) + **Export Trades CSV**.
4. **📐 Forex & XAU/USD Position Size Calculator:** Compute exact **Standard Lot Size**, risk amount (`$`), stop distance, and `1:1.5 / 1:2 / 1:3` Take Profit targets from any Kangaroo Tail high/low.
5. **🐍 Python Backtester & 📓 Research Notebook:** Reproduce every metric in Python (`python/kangaroo_backtest.py`) or run parameter sensitivity grids in `notebooks/kangaroo_tail_study.ipynb`.

---

## 🦘 Kangaroo Tail Rules (Strict Quantitative Criteria)

| Rule | Bullish Kangaroo Tail | Bearish Kangaroo Tail |
| :--- | :--- | :--- |
| **Tail Ratio** | Lower wick `≥ 65%` of total range (`high - low`) | Upper wick `≥ 65%` of total range |
| **Body Ratio** | `|close - open| ≤ 33%` of total range | `|close - open| ≤ 33%` of total range |
| **Outer 1/3 Close** | Open & Close both in the **top 1/3** of the bar | Open & Close both in the **bottom 1/3** of the bar |
| **Room to the Left** | `low < min(previous N lows)` | `high > max(previous N highs)` |
| **Entry & Stop Loss** | Buy Stop above `high`, SL below `low` | Sell Stop below `low`, SL above `high` |

---

## 📂 Repository Structure

```text
kangaroo-tail-trading-lab/
├── index.html                           # Live Interactive Web App (Dark/Light, EN/EL, PWA)
├── assets/preview.jpg                   # Hero preview banner
├── data/
│   ├── XAUUSD_1D.csv                    # 260 daily bars — Gold (XAU/USD)
│   ├── EURUSD_1D.csv                    # 260 daily bars — EUR/USD
│   └── GBPUSD_1D.csv                    # 260 daily bars — GBP/USD
├── python/
│   ├── kangaroo_backtest.py             # Zero-dependency Python detector & backtester
│   └── generate_market_data.py          # Synthetic OHLCV dataset generator
└── notebooks/
    └── kangaroo_tail_study.ipynb        # Quantitative parameter grid study
```

---

## 🚀 Quick Start

```bash
# Run the zero-dependency Python backtester on Gold (XAU/USD)
python python/kangaroo_backtest.py data/XAUUSD_1D.csv

# Or on EUR/USD
python python/kangaroo_backtest.py data/EURUSD_1D.csv
```

---

## 🇬🇷 Ελληνική Περίληψη

Διαδραστικό εργαλείο **Price Action & Quantitative Backtesting** για το μοτίβο **Kangaroo Tail** σε **XAU/USD (Χρυσό)** και **Forex** (EUR/USD, GBP/USD). Περιλαμβάνει live candlestick γράφημα με αυτόματη ανίχνευση σημάτων, sliders παραμέτρων, Equity Curve, υπολογιστή Lot Size για Χρυσό/Forex, καθώς και καθαρό κώδικα **Python** & **Jupyter Notebook**.

> ⚠️ **Disclaimer:** This project is strictly for **educational and quantitative research purposes**. It does not constitute financial or investment advice.
