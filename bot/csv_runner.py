"""Run the signal engine against an OHLC CSV file (close column required)."""
import argparse
import csv
from pathlib import Path

from bot.strategy import analyse


def load_candles(path: Path):
    with path.open("r", newline="", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
    if not rows or "close" not in rows[0]:
        raise ValueError("CSV must contain a header row with a 'close' column.")
    return [{"close": float(row["close"])} for row in rows]


def main():
    parser = argparse.ArgumentParser(description="MT5 BOT TRADER signal-only CSV test")
    parser.add_argument("csv_file", type=Path, help="CSV file with a close column")
    parser.add_argument("--symbol", default="EURUSD")
    parser.add_argument("--timeframe", default="M15")
    args = parser.parse_args()
    signal = analyse(load_candles(args.csv_file), args.symbol, args.timeframe)
    print(f"{signal.action} {signal.symbol} ({signal.timeframe}) at {signal.price}")
    print(f"RSI={signal.rsi} MACD={signal.macd} MACD signal={signal.macd_signal}")
    print(f"MA20={signal.ma_fast} MA50={signal.ma_slow}")
    print(signal.reason)


if __name__ == "__main__":
    main()
