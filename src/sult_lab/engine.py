"""Zero-dependency SOA Standard Ultimate Life Table (SULT) & Full Preliminary Term (FPT) Reserve Lab.

Implements exact Makeham mortality law used in SOA FAM-L / ALTAM:
  mu_x = A + B * c^x   (A = 0.00022, B = 2.7e-6, c = 1.124)
along with assurances, annuities, Net Level Premium (NLP) vs Full Preliminary Term (FPT) reserves,
Thiele recursion verification, and Gross Premium policy values.
"""

from __future__ import annotations

import math
from typing import Dict, List, Any


SULT_A = 0.00022
SULT_B = 2.7e-6
SULT_C = 1.124
OMEGA_AGE = 120


class SULTModel:
    def __init__(self, interest: float = 0.05, A: float = SULT_A, B: float = SULT_B, c: float = SULT_C):
        self.i = interest
        self.v = 1.0 / (1.0 + interest)
        self.d = interest / (1.0 + interest)
        self.delta = math.log(1.0 + interest)
        self.A = A
        self.B = B
        self.c = c
        self._ln_c = math.log(c)

    def tpx(self, x: float, t: float) -> float:
        """Exact survival probability _t p_x under Makeham's law."""
        if t < 0:
            raise ValueError("t must be non-negative")
        if t == 0:
            return 1.0
        if x + t >= OMEGA_AGE:
            return 0.0
        exponent = -self.A * t - (self.B / self._ln_c) * (self.c ** x) * ((self.c ** t) - 1.0)
        return math.exp(exponent)

    def tqx(self, x: float, t: float = 1.0) -> float:
        return 1.0 - self.tpx(x, t)

    def pure_endowment(self, x: int, n: int) -> float:
        """nEx = v^n * _n p_x."""
        return (self.v ** n) * self.tpx(x, n)

    def whole_life_assurance(self, x: int) -> float:
        """A_x = sum_{k=0}^{omega-x-1} v^{k+1} * _k p_x * q_{x+k}."""
        total = 0.0
        for k in range(OMEGA_AGE - x):
            total += (self.v ** (k + 1)) * self.tpx(x, k) * self.tqx(x + k, 1.0)
        return total

    def term_assurance(self, x: int, n: int) -> float:
        total = 0.0
        for k in range(n):
            total += (self.v ** (k + 1)) * self.tpx(x, k) * self.tqx(x + k, 1.0)
        return total

    def endowment_assurance(self, x: int, n: int) -> float:
        return self.term_assurance(x, n) + self.pure_endowment(x, n)

    def annuity_due(self, x: int, n: int | None = None) -> float:
        """Whole-life (n=None) or n-year temporary life annuity-due."""
        limit = (OMEGA_AGE - x) if n is None else n
        return sum((self.v ** k) * self.tpx(x, k) for k in range(limit))

    def annuity_due_mthly_woolhouse(self, x: int, m: int = 12) -> float:
        """Two-term Woolhouse approximation for m-thly whole-life annuity-due."""
        a_due = self.annuity_due(x)
        mu_x = self.A + self.B * (self.c ** x)
        return a_due - (m - 1.0) / (2.0 * m) - ((m * m - 1.0) / (12.0 * m * m)) * (self.delta + mu_x)

    def net_level_premium(self, x: int, face: float = 100000.0) -> float:
        return face * self.whole_life_assurance(x) / self.annuity_due(x)

    def fpt_premiums(self, x: int, face: float = 100000.0) -> Dict[str, float]:
        """Full Preliminary Term (FPT) valuation premiums: alpha (yr 1) and beta (yr 2+)."""
        alpha = face * self.term_assurance(x, 1)
        beta = face * self.whole_life_assurance(x + 1) / self.annuity_due(x + 1)
        return {"alpha_yr1": alpha, "beta_renewal": beta}

    def reserve_schedule(self, x: int, horizon: int = 30, face: float = 100000.0) -> Dict[str, Any]:
        """Compare Net Level Premium (NLP) vs Full Preliminary Term (FPT) reserves + Thiele check."""
        p_nlp = self.net_level_premium(x, face)
        fpt = self.fpt_premiums(x, face)
        beta_fpt = fpt["beta_renewal"]

        rows: List[Dict[str, float]] = []
        v_rec = 0.0
        max_thiele_err = 0.0
        for t in range(horizon + 1):
            age = x + t
            v_nlp = face * self.whole_life_assurance(age) - p_nlp * self.annuity_due(age)
            v_fpt = 0.0 if t <= 1 else (face * self.whole_life_assurance(age) - beta_fpt * self.annuity_due(age))
            max_thiele_err = max(max_thiele_err, abs(v_nlp - v_rec))
            rows.append({
                "year": t,
                "age": age,
                "qx": round(self.tqx(age, 1.0), 6),
                "v_nlp": round(v_nlp, 2),
                "v_fpt": round(v_fpt, 2),
                "zillmer_relief": round(v_nlp - v_fpt, 2),
            })
            # Advance exact Thiele recursion: (V_t + P)(1+i) = q_{x+t}*S + p_{x+t}*V_{t+1}
            q_t = self.tqx(age, 1.0)
            p_t = self.tpx(age, 1.0)
            v_rec = ((v_rec + p_nlp) * (1.0 + self.i) - q_t * face) / max(p_t, 1e-12)

        return {
            "issue_age": x,
            "interest": self.i,
            "face_amount": face,
            "Ax": round(self.whole_life_assurance(x), 6),
            "adue_x": round(self.annuity_due(x), 5),
            "adue_x_12": round(self.annuity_due_mthly_woolhouse(x, 12), 5),
            "net_level_premium": round(p_nlp, 2),
            "fpt_alpha_yr1": round(fpt["alpha_yr1"], 2),
            "fpt_beta_renewal": round(beta_fpt, 2),
            "max_thiele_recursion_error": round(max_thiele_err, 6),
            "schedule": rows,
        }
