"""Zero-dependency local LM Studio client for Delta-Neutral Funding Carry briefs."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Tuple

from .engine import FundingArbResult

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"


def _offline_briefing(res: FundingArbResult) -> str:
    return (
        "Offline Funding-Carry Desk Note (LM Studio not detected):\n"
        f"- Annualized APR={res.annualized_apr * 100:.2f}% | Sharpe={res.sharpe_ratio:.2f} | MaxDD={res.max_drawdown * 100:.2f}%.\n"
        f"- Funding Collected=${res.total_funding_pnl:,.2f} vs Fee Drag=${res.total_fee_drag:,.2f} -> Net PnL=${res.net_pnl:,.2f}.\n"
        f"- Active 8h Intervals: {res.active_periods}/{res.n_periods_8h} across {res.trades_executed} entries."
    )


def explain_funding_via_lm_studio(
    res: FundingArbResult,
    base_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 15.0,
) -> Tuple[str, bool]:
    """Send funding carry metrics to local LM Studio OpenAI-compatible endpoint."""
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 300,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a Crypto Delta-Neutral Desk Strategist. Summarize funding APR, fee drag efficiency, and regime risks in 3 crisp bullets.",
                },
                {
                    "role": "user",
                    "content": (
                        f"APR={res.annualized_apr*100:.2f}%, Sharpe={res.sharpe_ratio:.2f}, MaxDD={res.max_drawdown*100:.2f}%, "
                        f"FundingPnL=${res.total_funding_pnl:,.2f}, FeeDrag=${res.total_fee_drag:,.2f}, NetPnL=${res.net_pnl:,.2f}"
                    ),
                },
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return (text or _offline_briefing(res), True)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return (_offline_briefing(res), False)
