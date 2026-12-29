"""Unit tests for funding_arb."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from funding_arb import FundingArbConfig, backtest_funding_arb, demo_funding_rates_8h, generate_html_report


class TestFundingArb(unittest.TestCase):
    def test_positive_funding_regime_generates_positive_carry_and_apr(self) -> None:
        rates = [0.0002] * 90  # steady 2 bps per 8h
        res = backtest_funding_arb(rates, FundingArbConfig(capital=100_000.0))
        self.assertGreater(res.net_pnl, 0.0)
        self.assertGreater(res.annualized_apr, 0.05)
        self.assertEqual(res.trades_executed, 1)

    def test_negative_funding_regime_stays_flat_zero_trades(self) -> None:
        rates = [-0.0001] * 60
        res = backtest_funding_arb(rates)
        self.assertEqual(res.trades_executed, 0)
        self.assertEqual(res.active_periods, 0)
        self.assertAlmostEqual(res.net_pnl, 0.0, places=6)

    def test_higher_fees_reduce_net_pnl(self) -> None:
        rates = demo_funding_rates_8h(seed=42, n_days=120)
        low_f = backtest_funding_arb(rates, FundingArbConfig(roundtrip_fee_bps=2.0))
        high_f = backtest_funding_arb(rates, FundingArbConfig(roundtrip_fee_bps=30.0))
        self.assertGreater(low_f.net_pnl, high_f.net_pnl)

    def test_net_pnl_reconciles_funding_minus_fees(self) -> None:
        rates = demo_funding_rates_8h(seed=7, n_days=90)
        res = backtest_funding_arb(rates)
        self.assertAlmostEqual(res.net_pnl, res.total_funding_pnl - res.total_fee_drag, places=4)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            backtest_funding_arb([0.0001] * 3)
        with self.assertRaises(ValueError):
            backtest_funding_arb([0.0001] * 20, FundingArbConfig(capital=-100.0))

    def test_warm_svg_html_report_generation(self) -> None:
        res = backtest_funding_arb(demo_funding_rates_8h(seed=42, n_days=120))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "funding.html"
            doc = generate_html_report(res, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Funding Carry", doc)


if __name__ == "__main__":
    unittest.main()
