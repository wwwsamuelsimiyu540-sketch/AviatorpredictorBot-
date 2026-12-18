# MT5 BOT TRADER

A Python-based Forex trading system project, developed from an Android phone using GitHub.

## Current status

The `index.html` file contains the first responsive dashboard preview. It is a user-interface preview only: it does not fetch live prices, connect to a broker, or place trades.

## Planned modules

- Market data feed and currency-pair watchlist
- RSI, MACD and moving-average strategy indicators
- BUY, SELL and HOLD signal engine
- Manual signal approval
- Automatic execution through a compatible desktop MetaTrader 5 terminal
- Position sizing, stop loss, take profit and daily loss limits
- Historical backtesting and performance reporting
- Dashboard and trade history

## Architecture

- Android browser / GitHub Codespaces: development and project management
- Python: analysis, strategy, risk and application services
- Desktop Windows MT5 terminal: broker connection and order execution
- Demo account: initial integration and testing

The official MetaTrader 5 Python package communicates with a running desktop MT5 terminal; the Android MT5 app itself does not host Python Expert Advisors. Plan for a Windows computer or VPS for live terminal integration.

## Safety

All initial work must use historical data or a demo account. Automatic execution stays disabled until strategy tests, order validation, position sizing and hard risk limits are implemented. No strategy guarantees profit. Never commit broker passwords, API keys or other secrets.

## Run the dashboard preview

The current dashboard is static HTML. Open `index.html` in a browser, or enable GitHub Pages for the `main` branch (Settings → Pages → Deploy from a branch → `main` → `/(root)`).

## Project identity

Application name: **MT5 BOT TRADER**.
