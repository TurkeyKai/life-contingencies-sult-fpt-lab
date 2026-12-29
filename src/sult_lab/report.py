"""Warm editorial SVG HTML report generator for SULT & FPT Reserve Lab."""

from __future__ import annotations

from typing import Dict, Any

SHELL = '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8" />\n<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n<title>{title}</title>\n<style>\n  :root {{\n    --bg: #fbf7f0;\n    --card: #fffdf8;\n    --ink: #241f1a;\n    --muted: #6c6258;\n    --accent: #b85d2b;\n    --accent2: #2d6a4f;\n    --border: #e6dccf;\n  }}\n  * {{ box-sizing: border-box; }}\n  body {{\n    margin: 0; padding: 32px 18px;\n    background: var(--bg); color: var(--ink);\n    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Georgia, serif;\n    line-height: 1.6;\n  }}\n  .wrap {{ max-width: 980px; margin: 0 auto; }}\n  header {{\n    border-bottom: 2px solid var(--border);\n    padding-bottom: 18px; margin-bottom: 24px;\n  }}\n  .eyebrow {{\n    text-transform: uppercase; letter-spacing: 0.12em; font-size: 12px;\n    color: var(--accent); font-weight: 700;\n  }}\n  h1 {{ margin: 6px 0 8px; font-size: 30px; }}\n  .sub {{ color: var(--muted); margin: 0; font-size: 15px; }}\n  .kpis {{\n    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));\n    gap: 14px; margin: 22px 0;\n  }}\n  .kpi {{\n    background: var(--card); border: 1px solid var(--border);\n    border-radius: 12px; padding: 16px 18px;\n  }}\n  .kpi .lbl {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}\n  .kpi .val {{ font-size: 24px; font-weight: 700; margin-top: 4px; color: var(--ink); }}\n  .kpi .note {{ font-size: 12px; color: var(--accent2); margin-top: 2px; }}\n  .card {{\n    background: var(--card); border: 1px solid var(--border);\n    border-radius: 14px; padding: 22px; margin-bottom: 20px;\n  }}\n  h2 {{ margin: 0 0 12px; font-size: 19px; color: var(--accent); }}\n  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}\n  th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); }}\n  th {{ color: var(--muted); font-size: 12px; text-transform: uppercase; }}\n  .memo {{\n    white-space: pre-wrap; background: #f6efe4; padding: 16px;\n    border-left: 4px solid var(--accent); border-radius: 8px; font-size: 14px;\n  }}\n  footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 28px; }}\n</style>\n</head>\n<body>\n<div class="wrap">\n  <header>\n    <div class="eyebrow">{eyebrow}</div>\n    <h1>{title}</h1>\n    <p class="sub">{subtitle}</p>\n  </header>\n  <section class="kpis">{kpi_html}</section>\n  {body_html}\n  <footer>Generated with zero-dependency Python · Kai Teng (TurkeyKai) Quantitative &amp; Actuarial Portfolio</footer>\n</div>\n</body>\n</html>\n'


def build_reserve_svg(schedule: list[dict]) -> str:
    w, h = 860, 260
    pad_l, pad_r, pad_t, pad_b = 65, 25, 22, 36
    max_v = max(r["v_nlp"] for r in schedule) or 1.0
    max_t = max(r["year"] for r in schedule) or 1

    def pt(t: float, v: float) -> str:
        x = pad_l + (t / max_t) * (w - pad_l - pad_r)
        y = h - pad_b - (v / max_v) * (h - pad_t - pad_b)
        return f"{x:.1f},{y:.1f}"

    nlp_pts = " ".join(pt(r["year"], r["v_nlp"]) for r in schedule)
    fpt_pts = " ".join(pt(r["year"], r["v_fpt"]) for r in schedule)
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#f9f4eb;border-radius:10px">'
        f'<polyline fill="none" stroke="#b85d2b" stroke-width="3" points="{nlp_pts}"/>'
        f'<polyline fill="none" stroke="#2d6a4f" stroke-width="3" stroke-dasharray="7,5" points="{fpt_pts}"/>'
        f'<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-pad_r}" y2="{h-pad_b}" stroke="#cbbba7" stroke-width="1.5"/>'
        f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h-pad_b}" stroke="#cbbba7" stroke-width="1.5"/>'
        f'<text x="{pad_l+12}" y="34" font-size="12" font-weight="700" fill="#b85d2b">Solid: Net Level Premium Reserve (NLP)</text>'
        f'<text x="{pad_l+12}" y="52" font-size="12" font-weight="700" fill="#2d6a4f">Dashed: Full Preliminary Term Reserve (FPT)</text>'
        f'<text x="{w-pad_r}" y="{h-12}" text-anchor="end" font-size="11" fill="#6c6258">Policy Year t (0 to {max_t})</text>'
        "</svg>"
    )


def render_html_report(res: Dict[str, Any]) -> str:
    kpis = [
        ("Whole Life Ax", f"{res['Ax']:.5f}", f"Issue age x={res['issue_age']}, i={res['interest']*100:.1f}%"),
        ("Annuity-Due ä_x", f"{res['adue_x']:.4f}", f"Monthly ä_x^(12) = {res['adue_x_12']:.4f}"),
        ("Net Level Premium", f"${res['net_level_premium']:,.2f}/yr", f"Face ${res['face_amount']:,.0f}"),
        ("FPT Yr-1 / Renewal", f"${res['fpt_alpha_yr1']:,.0f} / ${res['fpt_beta_renewal']:,.0f}", f"Thiele err: {res['max_thiele_recursion_error']:.2e}"),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="lbl">{a}</div><div class="val">{b}</div><div class="note">{c}</div></div>'
        for a, b, c in kpis
    )
    sample_rows = [r for r in res["schedule"] if r["year"] in (0, 1, 2, 5, 10, 15, 20, 25, 30)]
    tr_html = "".join(
        f"<tr><td>Year {r['year']}</td><td>{r['age']}</td><td>{r['qx']*1000:.3f}&permil;</td><td>${r['v_nlp']:,.2f}</td><td>${r['v_fpt']:,.2f}</td><td>${r['zillmer_relief']:,.2f}</td></tr>"
        for r in sample_rows
    )
    body = f"""
  <div class="card">
    <h2>NLP vs Full Preliminary Term (FPT) Reserve Trajectory</h2>
    {build_reserve_svg(res["schedule"])}
  </div>
  <div class="card">
    <h2>Policy Value Schedule (SOA SULT Makeham Law)</h2>
    <table>
      <tr><th>Policy Year</th><th>Attained Age</th><th>Mortality q_x</th><th>NLP Reserve</th><th>FPT Reserve</th><th>FPT Expense Relief</th></tr>
      {tr_html}
    </table>
  </div>
"""
    return SHELL.format(
        eyebrow="Actuarial Science · SOA FAM-L / ALTAM Life Contingencies",
        title="SULT Life Contingencies & FPT Reserve Lab",
        subtitle="Exact Makeham survival model, Net Level Premium vs Full Preliminary Term reserves, and Thiele recursion verification.",
        kpi_html=kpi_html,
        body_html=body,
    )
