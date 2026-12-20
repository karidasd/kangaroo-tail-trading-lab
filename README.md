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

1. **📡 100% Real Historical Market Data (800 Daily Bars per Pair — ~3+ Years):** Exported directly from **MetaTrader 5 (MT5)** for **XAU/USD (Spot Gold)**, **EUR/USD**, **GBP/USD**, and **USD/JPY**, plus an automated **GitHub Actions** daily cron job (`.github/workflows/daily_data_update.yml`) and a local MT5 sync script (`python/fetch_mt5_data.py`).
2. **🚨 Multi-Pair Live Scanner:** Scans all 4 markets simultaneously and highlights the latest valid Bullish/Bearish Kangaroo Tail setups with Entry, Tail %, and 3-year backtest return.
3. **📈 Interactive Candlestick Chart + Auto S/R Zones + ATR Filter:** Zoom (`3M / 6M / 1Y / ALL`), auto-detected Swing Support/Resistance zones, ATR(14) volatility filter, optional EMA 50 trend filter, clickable **Trade Log** (plots Entry / SL / TP on chart), and **Upload OHLCV CSV**.
4. **🎲 Monte Carlo Risk Simulation (500 Runs) & Day-of-Week Analytics:** Shuffles closed trades 500 times to estimate Best / Median / Worst-case equity & 95th-percentile Max Drawdown, plus performance breakdown by weekday.
5. **⚡ TradingView Pine Script v5 (`tradingview/kangaroo_tail_indicator.pine`):** Copy–paste ready indicator with Entry/SL/TP lines and mobile/email **TradingView Alerts**.
6. **📐 Forex & XAU/USD Position Size Calculator:** Exact Standard Lot Size, risk amount (`$`), stop distance, and `1:1.5 / 1:2 / 1:3` targets.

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
├── index.html                               # Live Interactive Web App (Dark/Light, EN/EL, PWA)
├── manifest.json & icon.svg                 # Installable PWA config
├── assets/preview.jpg                       # Hero preview banner
├── .github/workflows/daily_data_update.yml  # Automated Mon-Fri daily data refresh (GitHub Actions)
├── tradingview/
│   └── kangaroo_tail_indicator.pine         # Ready-to-use TradingView Pine Script v5 indicator
├── data/
│   ├── XAUUSD_1D.csv                        # 800 real daily bars — Spot Gold (XAU/USD)
│   ├── EURUSD_1D.csv                        # 800 real daily bars — EUR/USD
│   ├── GBPUSD_1D.csv                        # 800 real daily bars — GBP/USD
│   └── USDJPY_1D.csv                        # 800 real daily bars — USD/JPY
├── python/
│   ├── kangaroo_backtest.py                 # Zero-dependency Python detector & backtester
│   ├── fetch_mt5_data.py                    # Direct MetaTrader 5 (MT5) OHLCV exporter
│   └── fetch_real_data.py                   # Stooq public CSV updater (used by GitHub Actions)
└── notebooks/
    └── kangaroo_tail_study.ipynb            # Quantitative parameter grid study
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
