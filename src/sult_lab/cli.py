"""CLI entrypoint for SULT Life Contingencies & FPT Reserve Lab."""

from __future__ import annotations

import argparse
import os
from sult_lab.engine import SULTModel
from sult_lab.report import render_html_report


def main() -> None:
    parser = argparse.ArgumentParser(description="SOA SULT Life Contingencies & FPT Reserve Lab")
    parser.add_argument("--age", type=int, default=35)
    parser.add_argument("--interest", type=float, default=0.05)
    parser.add_argument("--face", type=float, default=100000.0)
    parser.add_argument("--horizon", type=int, default=30)
    parser.add_argument("--out-html", default="docs/sample_report.html")
    args = parser.parse_args()

    model = SULTModel(interest=args.interest)
    res = model.reserve_schedule(x=args.age, horizon=args.horizon, face=args.face)
    os.makedirs(os.path.dirname(args.out_html) or ".", exist_ok=True)
    with open(args.out_html, "w", encoding="utf-8") as f:
        f.write(render_html_report(res))
    print(f"SULT age={args.age}: NLP=${res['net_level_premium']:,.2f}, FPT_beta=${res['fpt_beta_renewal']:,.2f}, Thiele_err={res['max_thiele_recursion_error']:.2e}")


if __name__ == "__main__":
    main()
