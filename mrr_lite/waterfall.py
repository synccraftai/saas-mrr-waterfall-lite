"""Exact Decimal MRR waterfall with annual-to-monthly amortization & identity assertion."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List

PENNY = Decimal("0.01")


def _add_months(ym: str, delta: int) -> str:
    y, m = int(ym[:4]), int(ym[5:7])
    ny, nm = divmod(y * 12 + (m - 1) + delta, 12)
    return f"{ny:04d}-{nm + 1:02d}"


def compute_waterfall_from_rows(rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    cust_m: Dict[str, Dict[str, Decimal]] = defaultdict(lambda: defaultdict(lambda: Decimal("0.00")))
    months_set: set[str] = set()
    for r in rows:
        cid = r["customer_id"]
        amt = Decimal(str(r["amount_usd"]))
        if r.get("billing_interval", "monthly").lower() == "annual":
            m_val = (amt / Decimal("12")).quantize(PENNY, ROUND_HALF_UP)
            for k in range(12):
                ym = _add_months(r["start_month"], k)
                cust_m[cid][ym] += m_val
                months_set.add(ym)
        else:
            ym = r["start_month"]
            cust_m[cid][ym] += amt.quantize(PENNY, ROUND_HALF_UP)
            months_set.add(ym)

    ever_active: set[str] = set()
    prev: Dict[str, Decimal] = {}
    out: List[Dict[str, str]] = []
    for ym in sorted(months_set):
        cur = {cid: mm[ym] for cid, mm in cust_m.items() if mm.get(ym, Decimal("0")) > 0}
        beg = new_m = exp_m = react_m = contr_m = churn_m = Decimal("0.00")
        end_m = sum(cur.values(), Decimal("0.00"))
        for cid in set(prev) | set(cur):
            pv = prev.get(cid, Decimal("0.00"))
            cv = cur.get(cid, Decimal("0.00"))
            beg += pv
            if pv == 0 and cv > 0:
                if cid in ever_active:
                    react_m += cv
                else:
                    new_m += cv
                    ever_active.add(cid)
            elif pv > 0 and cv == 0:
                churn_m += pv
            elif cv > pv:
                exp_m += cv - pv
            elif cv < pv:
                contr_m += pv - cv
        assert beg + new_m + exp_m + react_m - contr_m - churn_m == end_m, f"Identity failed in {ym}"
        out.append({
            "month": ym,
            "beginning_mrr": str(beg),
            "new_mrr": str(new_m),
            "expansion_mrr": str(exp_m),
            "reactivation_mrr": str(react_m),
            "contraction_mrr": str(contr_m),
            "churned_mrr": str(churn_m),
            "ending_mrr": str(end_m),
        })
        prev = cur
    return out
