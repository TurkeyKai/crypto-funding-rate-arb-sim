"""Delta-Neutral Perpetual Swap Funding-Rate Carry Arbitrage Backtester."""

from .engine import (
    FundingArbConfig,
    FundingArbResult,
    backtest_funding_arb,
    demo_funding_rates_8h,
)
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_funding_via_lm_studio
from .report import generate_html_report

__all__ = [
    "DEFAULT_LM_STUDIO_URL",
    "FundingArbConfig",
    "FundingArbResult",
    "backtest_funding_arb",
    "demo_funding_rates_8h",
    "explain_funding_via_lm_studio",
    "generate_html_report",
]
