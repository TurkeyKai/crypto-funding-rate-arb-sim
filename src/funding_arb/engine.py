"""Zero-dependency Delta-Neutral Spot vs Perpetual Funding-Rate Carry Simulator."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Sequence


@dataclass(frozen=True)
class FundingArbConfig:
    capital: float = 100_000.0
    entry_threshold_bps: float = 0.8  # enter when 8h funding >= 0.8 bps
    exit_threshold_bps: float = -0.2  # exit when 8h funding < -0.2 bps
    roundtrip_fee_bps: float = 8.0  # spot + perp entry/exit fees
    leverage_on_perp: float = 2.0  # capital split: 2/3 spot, 1/3 perp collateral at 2x


@dataclass(frozen=True)
class FundingArbResult:
    n_periods_8h: int
    active_periods: int
    trades_executed: int
    total_funding_pnl: float
    total_fee_drag: float
    net_pnl: float
    annualized_apr: float
    max_drawdown: float
    sharpe_ratio: float
    equity_curve: List[float]


def backtest_funding_arb(
    funding_rates_8h: Sequence[float],
    cfg: FundingArbConfig = FundingArbConfig(),
) -> FundingArbResult:
    """Backtest delta-neutral Long Spot + Short Perp funding carry over 8-hour intervals (3/day)."""
    if len(funding_rates_8h) < 9:
        raise ValueError("Need at least 9 eight-hour funding intervals")
    if cfg.capital <= 0.0 or cfg.leverage_on_perp <= 0.0:
        raise ValueError("capital and leverage_on_perp must be positive")

    # Deployed notional per $1 capital: spot uses 1/(1 + 1/L), perp margin uses (1/L)/(1 + 1/L)
    notional_ratio = cfg.leverage_on_perp / (1.0 + cfg.leverage_on_perp)
    entry_th = cfg.entry_threshold_bps / 10000.0
    exit_th = cfg.exit_threshold_bps / 10000.0
    half_fee = (cfg.roundtrip_fee_bps / 2.0) / 10000.0

    equity = cfg.capital
    peak = equity
    max_dd = 0.0
    in_pos = False
    active = 0
    trades = 0
    tot_fund = 0.0
    tot_fees = 0.0
    curve = [equity]
    period_rets: List[float] = []

    for rate in funding_rates_8h:
        prev_eq = equity
        notional = equity * notional_ratio
        if not in_pos and rate >= entry_th:
            fee = notional * half_fee
            equity -= fee
            tot_fees += fee
            in_pos = True
            trades += 1
        elif in_pos and rate < exit_th:
            fee = notional * half_fee
            equity -= fee
            tot_fees += fee
            in_pos = False

        if in_pos:
            active += 1
            pnl = notional * rate
            equity += pnl
            tot_fund += pnl

        peak = max(peak, equity)
        max_dd = min(max_dd, (equity - peak) / peak)
        curve.append(equity)
        period_rets.append((equity - prev_eq) / max(prev_eq, 1e-9))

    n = len(funding_rates_8h)
    years = n / (3.0 * 365.0)
    net_pnl = equity - cfg.capital
    apr = ((equity / cfg.capital) ** (1.0 / max(years, 1e-6)) - 1.0) if equity > 0 else -1.0
    mean_r = sum(period_rets) / n
    var_r = sum((r - mean_r) ** 2 for r in period_rets) / max(1, n - 1)
    std_r = math.sqrt(var_r)
    sharpe = (mean_r / std_r) * math.sqrt(3.0 * 365.0) if std_r > 1e-12 else 0.0

    return FundingArbResult(
        n_periods_8h=n,
        active_periods=active,
        trades_executed=trades,
        total_funding_pnl=tot_fund,
        total_fee_drag=tot_fees,
        net_pnl=net_pnl,
        annualized_apr=apr,
        max_drawdown=max_dd,
        sharpe_ratio=sharpe,
        equity_curve=curve,
    )


def demo_funding_rates_8h(seed: int = 42, n_days: int = 180) -> List[float]:
    """Realistic AR(1) crypto 8-hour perpetual funding rate series (~0.01% baseline with bull spikes)."""
    rng = random.Random(seed)
    r = 0.00012
    out: List[float] = []
    for _ in range(n_days * 3):
        r = 0.85 * r + 0.15 * 0.00014 + rng.gauss(0.0, 0.00009)
        out.append(max(-0.0005, min(0.0012, r)))
    return out
