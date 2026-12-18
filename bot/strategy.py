"""Combined RSI + MACD + moving-average signal engine.

This is a signal-only module: it analyses candle data and never sends orders.
Candles must be ordered oldest first and contain a numeric 'close' field.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class Signal:
    action: str
    symbol: str
    timeframe: str
    price: float
    rsi: float
    macd: float
    macd_signal: float
    ma_fast: float
    ma_slow: float
    reason: str


def _ema_aligned(values: Sequence[float], period: int) -> list[float | None]:
    if period <= 0:
        raise ValueError("EMA period must be positive")
    result: list[float | None] = [None] * len(values)
    if len(values) < period:
        return result
    alpha = 2.0 / (period + 1)
    current = sum(values[:period]) / period
    result[period - 1] = current
    for index in range(period, len(values)):
        current = values[index] * alpha + current * (1 - alpha)
        result[index] = current
    return result


def _rsi(values: Sequence[float], period: int = 14) -> float:
    if len(values) <= period:
        raise ValueError("Not enough candles for RSI.")
    changes = [values[i] - values[i - 1] for i in range(1, len(values))]
    gains = [max(change, 0.0) for change in changes]
    losses = [max(-change, 0.0) for change in changes]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for gain, loss in zip(gains[period:], losses[period:]):
        avg_gain = (avg_gain * (period - 1) + gain) / period
        avg_loss = (avg_loss * (period - 1) + loss) / period
    if avg_loss == 0:
        return 100.0 if avg_gain > 0 else 50.0
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))


def analyse(
    candles: Sequence[dict],
    symbol: str,
    timeframe: str = "M15",
    rsi_period: int = 14,
    ema_fast: int = 12,
    ema_slow: int = 26,
    macd_signal_period: int = 9,
    trend_ma_fast: int = 20,
    trend_ma_slow: int = 50,
) -> Signal:
    closes = [float(candle["close"]) for candle in candles]
    required = max(rsi_period + 1, ema_slow + macd_signal_period, trend_ma_slow)
    if len(closes) < required:
        raise ValueError(f"Need at least {required} candles; received {len(closes)}.")

    fast = _ema_aligned(closes, ema_fast)
    slow = _ema_aligned(closes, ema_slow)
    macd_values = [
        fast_value - slow_value
        for fast_value, slow_value in zip(fast, slow)
        if fast_value is not None and slow_value is not None
    ]
    macd_signal_values = _ema_aligned(macd_values, macd_signal_period)
    macd_value = macd_values[-1]
    macd_signal_value = macd_signal_values[-1]
    if macd_signal_value is None:
        raise ValueError("Not enough candles to calculate the MACD signal line.")

    rsi_value = _rsi(closes, rsi_period)
    ma_fast = sum(closes[-trend_ma_fast:]) / trend_ma_fast
    ma_slow = sum(closes[-trend_ma_slow:]) / trend_ma_slow
    price = closes[-1]

    bullish_trend = price > ma_fast > ma_slow
    bearish_trend = price < ma_fast < ma_slow
    bullish_momentum = macd_value > macd_signal_value and 50 < rsi_value < 70
    bearish_momentum = macd_value < macd_signal_value and 30 < rsi_value < 50

    if bullish_trend and bullish_momentum:
        action, reason = "BUY", "Uptrend confirmed by RSI and MACD momentum."
    elif bearish_trend and bearish_momentum:
        action, reason = "SELL", "Downtrend confirmed by RSI and MACD momentum."
    else:
        action, reason = "HOLD", "Indicator conditions do not agree; wait for confirmation."

    return Signal(action, symbol, timeframe, price, round(rsi_value, 2),
                  round(macd_value, 6), round(macd_signal_value, 6),
                  round(ma_fast, 6), round(ma_slow, 6), reason)
