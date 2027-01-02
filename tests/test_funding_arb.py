"""Unit tests for funding_arb."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from funding_arb import (
    FundingArbConfig,
    backtest_funding_arb,
    demo_funding_rates_8h,
    explain_funding_via_lm_studio,
    generate_html_report,
)
from funding_arb.cli import main as cli_main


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

    def test_lm_studio_offline_fallback(self) -> None:
        res = backtest_funding_arb(demo_funding_rates_8h(seed=42, n_days=90))
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            txt, live = explain_funding_via_lm_studio(res)
        self.assertFalse(live)
        self.assertIn("Offline Funding-Carry Desk Note", txt)

    def test_lm_studio_live_mock(self) -> None:
        res = backtest_funding_arb(demo_funding_rates_8h(seed=42, n_days=90))

        class _R(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return None

        payload = json.dumps({"choices": [{"message": {"content": "Positive 8h carry exceeds roundtrip fee drag."}}]}).encode()
        with patch("urllib.request.urlopen", return_value=_R(payload)):
            txt, live = explain_funding_via_lm_studio(res)
        self.assertTrue(live)
        self.assertIn("fee drag", txt)

    def test_cli_with_lm_studio_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "funding_cli.html"
            with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
                rc = cli_main(["--days", "60", "--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            self.assertIn("Carry Desk Memo", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
