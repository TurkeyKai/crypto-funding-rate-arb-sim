"""Warm editorial HTML + SVG report for Delta-Neutral Funding Rate Arbitrage."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .engine import FundingArbResult


def _equity_svg(res: FundingArbResult) -> str:
    w, h = 760, 260
    pad_l, pad_r, pad_t, pad_b = 68, 24, 24, 40
    vals = res.equity_curve
    lo, hi = min(vals) * 0.995, max(vals) * 1.005
    n = len(vals)

    def sx(i: int) -> float:
        return pad_l + (i / max(1, n - 1)) * (w - pad_l - pad_r)

    def sy(v: float) -> float:
        return pad_t + ((hi - v) / max(1e-6, hi - lo)) * (h - pad_t - pad_b)

    pts = " ".join(f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(vals))
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">'
        f'<rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>'
        f'<polyline points="{pts}" fill="none" stroke="#c2410c" stroke-width="2.6"/>'
        f'<text x="{w / 2:.1f}" y="{h - 10}" text-anchor="middle" font-size="12" fill="#6b5545">Delta-Neutral Funding Carry Equity Curve ({res.n_periods_8h} x 8h Intervals)</text>'
        f'</svg>'
    )


def generate_html_report(
    res: FundingArbResult,
    briefing: Optional[str] = None,
    used_lm_studio: bool = False,
    output_path: Optional[Path] = None,
) -> str:
    brief_html = ""
    if briefing:
        src = "Local LM Studio Live" if used_lm_studio else "Offline Deterministic Fallback"
        brief_html = f'<div style="margin-top:16px;padding:14px;background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;"><h2>Carry Desk Memo ({src})</h2><pre style="white-space:pre-wrap;font-family:inherit;margin:0;">{briefing}</pre></div>'
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Delta-Neutral Funding Rate Arbitrage Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0;}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px;}}
.kpi .lbl{{font-size:12px;color:#7c2d12;text-transform:uppercase;}} .kpi .val{{font-size:21px;font-weight:700;color:#c2410c;margin-top:4px;}}
</style></head><body><div class="wrap">
<h1>Delta-Neutral Spot vs Perpetual Funding Carry Report</h1>
<div class="kpis">
  <div class="kpi"><div class="lbl">Annualized APR</div><div class="val">{res.annualized_apr * 100:.2f}%</div></div>
  <div class="kpi"><div class="lbl">Sharpe Ratio</div><div class="val">{res.sharpe_ratio:.2f}</div></div>
  <div class="kpi"><div class="lbl">Net PnL</div><div class="val">${res.net_pnl:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Max Drawdown</div><div class="val">{res.max_drawdown * 100:.2f}%</div></div>
</div>
<h2>Cumulative Carry Equity Curve</h2>
{_equity_svg(res)}
<p>Funding Collected: <strong>${res.total_funding_pnl:,.2f}</strong> | Fee Drag: <strong>${res.total_fee_drag:,.2f}</strong> | Active Intervals: <strong>{res.active_periods}/{res.n_periods_8h}</strong> | Entries: <strong>{res.trades_executed}</strong></p>
{brief_html}
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
