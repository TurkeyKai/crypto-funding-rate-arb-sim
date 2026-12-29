# Delta-Neutral Spot vs Perpetual Funding-Rate Arbitrage (`crypto-funding-rate-arb-sim`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** delta-neutral funding-rate carry backtester simulating Long Spot + Short Perpetual Swap portfolios across 8-hour funding intervals with entry/exit threshold gating, maker/taker fees, leverage-adjusted collateral efficiency, annualized APR, and Sharpe ratio.  
> 零依赖纯 Python 永续合约资金费率 Delta 中性套利回测器（现货多头 + 永续空头），模拟 8 小时结算周期、手续费损耗、杠杆资金利用率与年化收益/夏普比率。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/crypto-funding-rate-arb-sim.git
cd crypto-funding-rate-arb-sim
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m funding_arb --report docs/sample_funding_report.html
open docs/sample_funding_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
