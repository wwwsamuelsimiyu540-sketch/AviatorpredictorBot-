"""Combined RSI + MACD + moving-average signal engine.

This module only analyses supplied candle data. It never sends broker orders.
Candles are dictionaries with a numeric 'close' value, ordered oldest first.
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
    rsi: float | None
    macd: float | None
    macd_signal: float | None
    ma_fast: float | None
    ma_slow: float | None
    reason: str


def _ema(values: Sequence[float], period: int) -> list[float]:
    if period <= 0:
        raise ValueError("EMA period must be positive")
    if len(values) < period:
        return []
    alpha = 2.0 / (period + 1)
    result = [sum(values[:period]) / period]
    for value in values[period:]:
        result.append((value * alpha) + (result[-1] * (1 - alpha)))
    return result


def _rsi(values: Sequence[float], period: int = 14) -> float | None:
    if len(values) <= period:
        return None
    changes = [values[i] - values[i - 1] for i in range(1, len(values))]
    gains = [max(change, 0.0) for change in changes]
    losses = [max(-change, 0.0) for change in changes]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for gain, loss in zip(gains[period:], losses[period:]):
        avg_gain = ((avg_gain * (period - 1)) + gain) / period
        avg_loss = ((avg_loss * (period - 1)) + loss) / period
    if avg_loss == 0:
        return 100.0 if avg_gain > 0 else 50.0
    relative_strength = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + relative_strength))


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
    """Return BUY, SELL or HOLD after checking all three indicator groups."""
    closes = [float(candle["close"]) for candle in candles]
    required = max(rsi_period + 1, ema_slow + macd_signal_period, trend_ma_slow)
    if len(closes) < required:
        raise ValueError(
            f"Need at least {required} candles for the configured indicators; "
            f"received {len(closes)}."
        )

    fast_ema = _ema(closes, ema_fast)
    slow_ema = _ema(closes, ema_slow)
    macd_line = [fast - slow for fast, slow in zip(fast_ema[-len(slow_ema):], slow_ema)]
    signal_line = _ema(macd_line, macd_signal_period)
    if not signal_line:
        raise ValueError("Not enough candles to calculate the MACD signal line.")

    macd_value = macd_line[-1]
    macd_signal_value = signal_line[-1]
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

    return Signal(
        action=action,
        symbol=symbol,
        timeframe=timeframe,
        price=price,
        rsi=round(rsi_value, 2),
        macd=round(macd_value, 6),
        macd_signal=round(macd_signal_value, 6),
        ma_fast=round(ma_fast, 6),
        ma_slow=round(ma_slow, 6),
        reason=reason,
    )
