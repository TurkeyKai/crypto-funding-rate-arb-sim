"""Delta-Neutral Perpetual Swap Funding-Rate Carry Arbitrage Backtester."""

from .engine import (
    FundingArbConfig,
    FundingArbResult,
    backtest_funding_arb,
    demo_funding_rates_8h,
)
from .report import generate_html_report

__all__ = [
    "FundingArbConfig",
    "FundingArbResult",
    "backtest_funding_arb",
    "demo_funding_rates_8h",
    "generate_html_report",
]
