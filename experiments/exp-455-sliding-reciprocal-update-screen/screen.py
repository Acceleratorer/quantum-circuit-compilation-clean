"""Check the shifted reciprocal identity and price its direct coefficient update."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "exp-442-gap-block"))
sys.path.insert(0, str(ROOT / "experiments" / "exp-436-shared-feedback"))
import block
from shared import fixtures


def inverse_series(a, field):
    if not a or a[0] != 1:
        raise ValueError("series must have constant term one")
    out = [1]
    for n in range(1, len(a)):
        value = 0
        for i in range(1, n + 1):
            value ^= field.mul(a[i], out[n - i])
        out.append(value)
    return out


def divide_unit(numerator, denominator, field):
    if not denominator or denominator[0] != 1:
        raise ValueError("denominator must have constant term one")
    out = [numerator[0]]
    for n in range(1, len(numerator)):
        value = numerator[n]
        for i in range(1, n + 1):
            value ^= field.mul(denominator[i], out[n - i])
        out.append(value)
    return out


def check_shift(a, m, field):
    """Verify H_(m+1) and its reciprocal update from H_m."""
    if len(a) < 2 * m + 2 or not a[m] or not a[m + 1]:
        return False

    inv_m = field.inv(a[m])
    inv_next = field.inv(a[m + 1])
    h = [field.mul(a[m + t], inv_m) for t in range(m + 2)]
    f = inverse_series(h, field)
    scale = field.mul(a[m], inv_next)
    h_next = [field.mul(a[m + 1 + t], inv_next) for t in range(m + 1)]

    # H_(m+1) = (A_m/A_(m+1)) * (H_m - 1) / x.
    if [field.mul(scale, x) for x in h[1:]] != h_next:
        raise AssertionError(("H shift", m, a))

    direct = inverse_series(h_next, field)
    # F_(m+1) = F_m / ((A_m/A_(m+1)) * (1 + F_m) / x).
    shifted_inverse = [field.mul(scale, f[t + 1]) for t in range(m + 1)]
    if shifted_inverse[0] != 1:
        raise AssertionError(("normalization", m, a))
    updated = divide_unit(f[:m + 1], shifted_inverse, field)
    if updated != direct:
        raise AssertionError(("F shift", m, a, updated, direct))
    return True


def row_to_a(row, field):
    if not row or not row[0]:
        return None
    r = field.mul(row[1], field.inv(row[0]))
    r2 = field.mul(r, r)
    return [x ^ (field.mul(r2, row[n - 2]) if n >= 2 else 0)
            for n, x in enumerate(row)]


def main():
    gf4 = block.bm.GF2Field(2, 7)
    gf4_checked = gf4_skipped = 0
    for a in product(range(4), repeat=8):
        for m in (2, 3):
            if check_shift(a, m, gf4):
                gf4_checked += 1
            else:
                gf4_skipped += 1

    gf4096_rows = gf4096_zero_s0 = gf4096_checked = gf4096_skipped = 0
    by_m = Counter()
    for _, _, row in fixtures():
        gf4096_rows += 1
        a = row_to_a(row, block.field)
        if a is None:
            gf4096_zero_s0 += 1
            continue
        for m in range(2, 35):
            if check_shift(a, m, block.field):
                gf4096_checked += 1
                by_m[str(m)] += 1
            else:
                gf4096_skipped += 1

    updates = range(2, 35)
    direct_products = sum(m * (m + 1) // 2 for m in updates)
    result = {
        "experiment": "exp-455",
        "status": "negative_naive_update_cost",
        "identity": "H_(m+1)=(A_m/A_(m+1))*(H_m-1)/x; F_(m+1)=F_m/((A_m/A_(m+1))*(1+F_m)/x)",
        "gf4_exhaustive_sequences": 4 ** 8,
        "gf4_checked_shifts": gf4_checked,
        "gf4_skipped_zero_pivot_shifts": gf4_skipped,
        "gf4096_fixture_rows": gf4096_rows,
        "gf4096_rows_with_zero_s0": gf4096_zero_s0,
        "gf4096_checked_shifts": gf4096_checked,
        "gf4096_skipped_zero_pivot_shifts": gf4096_skipped,
        "gf4096_checks_by_m": dict(sorted(by_m.items(), key=lambda item: int(item[0]))),
        "direct_update_m_range_inclusive": [2, 34],
        "direct_unit_series_division_field_products": direct_products,
        "field_product_toffoli_price": 42,
        "direct_update_toffoli_like": direct_products * 42,
        "exp449_remaining_reserve_toffoli_like": 82056.065,
        "reserve_field_products_at_42t_each": 82056.065 / 42,
        "selector_zero_guard_normalization_and_cleanup_priced": False,
        "simulator_run": False,
        "official_verifier_run": False,
        "conclusion": "The shifted reciprocal identity is exact, but its direct coefficient-division update costs 299838T over m=2..34 before branch controls and cleanup, above the 82056.065T reserve.",
    }
    out = Path(__file__).resolve().parent / "result.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
