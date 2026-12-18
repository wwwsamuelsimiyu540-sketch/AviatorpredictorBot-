"""Pre-trade risk checks. No order execution is performed here."""
from dataclasses import dataclass


@dataclass(frozen=True)
class RiskDecision:
    allowed: bool
    reason: str


def check_trade(
    *,
    stop_loss_present: bool,
    open_positions: int,
    max_open_positions: int,
    daily_loss_percent: float,
    max_daily_loss_percent: float,
    automatic_trading_enabled: bool,
    mode: str,
) -> RiskDecision:
    if mode not in {"manual", "automatic"}:
        return RiskDecision(False, "Trading mode must be manual or automatic.")
    if not stop_loss_present:
        return RiskDecision(False, "Trade rejected: a stop loss is required.")
    if open_positions >= max_open_positions:
        return RiskDecision(False, "Trade rejected: maximum open positions reached.")
    if daily_loss_percent >= max_daily_loss_percent:
        return RiskDecision(False, "Trading paused: daily loss limit reached.")
    if mode == "automatic" and not automatic_trading_enabled:
        return RiskDecision(False, "Automatic execution is disabled in this build.")
    return RiskDecision(True, "Risk checks passed. Manual approval is still required.")
