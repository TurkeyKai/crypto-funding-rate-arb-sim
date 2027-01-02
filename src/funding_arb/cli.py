"""CLI for Delta-Neutral Funding Rate Arbitrage Simulator."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import FundingArbConfig, backtest_funding_arb, demo_funding_rates_8h
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_funding_via_lm_studio
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Delta-Neutral Spot vs Perpetual Funding Rate Arbitrage Simulator")
    parser.add_argument("--days", type=int, default=180)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    rates = demo_funding_rates_8h(n_days=args.days)
    res = backtest_funding_arb(rates, FundingArbConfig())
    print(f"=== Delta-Neutral Funding Carry ({args.days}d, {res.n_periods_8h} x 8h) ===")
    print(f"  APR={res.annualized_apr*100:.2f}% | Sharpe={res.sharpe_ratio:.2f} | NetPnL=${res.net_pnl:,.2f} | Fees=${res.total_fee_drag:,.2f} | MaxDD={res.max_drawdown*100:.2f}%")
    brief, live = (None, False)
    if args.lm_studio:
        brief, live = explain_funding_via_lm_studio(res, base_url=args.lm_studio_url, model=args.model)
        print(f"\n{brief}")
    if args.report is not None:
        generate_html_report(res, briefing=brief, used_lm_studio=live, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
