# MT5 BOT TRADER

A Forex strategy project with both manual-approval and automatic modes planned.

## Selected configuration

- Modes: manual approval and automatic (automatic execution disabled by default)
- Symbols: EURUSD, GBPUSD, USDJPY
- Initial strategy: combined RSI(14) + MACD(12, 26, 9) + SMA(20, 50)
- Initial timeframe: M15
- Risk defaults: 0.5% risk per trade, 2% daily loss limit, maximum 2 open positions
- Environment: demo-first

## Current stage: signal engine

The Python engine analyses candle closing prices and returns BUY, SELL or HOLD. The risk module blocks trades that fail basic safety checks. No broker connection or order execution is included yet.

### Run locally

Python 3.10 or later:

```bash
python -m unittest discover -s tests
python -m bot.csv_runner sample_data/SYNTHETIC_EURUSD_M15.csv --symbol EURUSD --timeframe M15
```

The included sample candles are synthetic test data, not real market prices. CSV files must contain a `close` column and enough candles for the configured indicators.

## Planned stages

1. Signal engine and unit tests (current)
2. Market data connection to an MT5 demo terminal
3. Manual signal approval
4. Demo order execution with stop-loss and take-profit validation
5. Automatic mode behind an explicit enable switch and hard risk limits
6. Backtesting, logs, dashboard integration and deployment

## Runtime architecture

The dashboard can be opened on Android. The Python service and MetaTrader 5 Python integration require a compatible Windows computer or Windows VPS with the desktop MT5 terminal running. The Android MT5 app alone cannot host this Python service.

## Safety

Automatic execution is disabled by default. Use historical data and a broker demo account first. Require a stop loss, test order sizing and daily loss controls before any live trading. No strategy guarantees profit. Never commit broker passwords, API keys or account secrets to GitHub.
