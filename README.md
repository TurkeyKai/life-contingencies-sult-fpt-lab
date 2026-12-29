# SULT Life Contingencies & FPT Reserve Lab (`life-contingencies-sult-fpt-lab`)

> **Zero-dependency Python actuarial lab** implementing the official **SOA Standard Ultimate Life Table (SULT) Makeham mortality law** ($\mu_x = A + Bc^x$), life assurances/annuities, **Woolhouse $m$-thly approximations**, **Net Level Premium (NLP) vs Full Preliminary Term (FPT) reserves**, and **Thiele recursive policy-value verification**.
>
> **零依赖精算寿险准备金与 SULT 生命表实验室**：完整覆盖北美精算师协会（SOA FAM-L / ALTAM）标准终极生命表 Makeham 死亡率模型、终身/定期/两全寿险精算现值、均衡纯保费准备金（NLP）与完全修正准备金（FPT）对比，以及 Thiele 递归精确校验。

---

## Step-by-Step Actuarial Walkthrough / 新手精算原理拆解

1. **Makeham Survival Law**: $\mu_x = 0.00022 + 2.7\times 10^{-6} \cdot 1.124^x$. Survival probability is computed analytically without lookup table rounding errors.
2. **Exact Identity Verification**: For every age $x$, $A_x = 1 - d\ddot{a}_x$, verified directly in our unit test suite.
3. **Why Full Preliminary Term (FPT)?** Real life insurers incur heavy first-year acquisition commissions. FPT sets Year-1 reserve ${}_1 V^{\text{FPT}} = 0$ by treating Year 1 as 1-year term insurance ($\alpha = A^1_{x:\overline{1}|}$) and Year 2+ as a policy issued at age $x+1$ ($\beta = P_{x+1}$), giving transparent Zillmer expense relief.

---

## Quick Start / 运行方法
```bash
PYTHONPATH=src python3 -m sult_lab.cli --age 35 --interest 0.05 --face 100000 --out-html docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
