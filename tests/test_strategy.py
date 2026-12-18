import unittest

from bot.risk import check_trade
from bot.strategy import analyse


class StrategyTests(unittest.TestCase):
    def test_insufficient_candles_are_rejected(self):
        with self.assertRaises(ValueError):
            analyse([{"close": 1.0}] * 20, "EURUSD")

    def test_signal_is_one_of_allowed_actions(self):
        # A deterministic rising series exercises the indicator calculations.
        candles = [{"close": 1.0 + (i * 0.001)} for i in range(100)]
        result = analyse(candles, "EURUSD")
        self.assertIn(result.action, {"BUY", "SELL", "HOLD"})
        self.assertEqual(result.symbol, "EURUSD")

    def test_automatic_mode_is_blocked_by_default(self):
        decision = check_trade(
            stop_loss_present=True,
            open_positions=0,
            max_open_positions=2,
            daily_loss_percent=0,
            max_daily_loss_percent=2,
            automatic_trading_enabled=False,
            mode="automatic",
        )
        self.assertFalse(decision.allowed)

    def test_missing_stop_loss_blocks_trade(self):
        decision = check_trade(
            stop_loss_present=False,
            open_positions=0,
            max_open_positions=2,
            daily_loss_percent=0,
            max_daily_loss_percent=2,
            automatic_trading_enabled=False,
            mode="manual",
        )
        self.assertFalse(decision.allowed)


if __name__ == "__main__":
    unittest.main()
