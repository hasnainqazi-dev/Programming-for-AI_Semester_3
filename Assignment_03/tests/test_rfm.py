"""Unit tests on tiny synthetic data. Run: python -m pytest tests -q   (or python tests/test_rfm.py)"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import rfm_lib as L


def tx(inv, code, q, p, cust, date, country="United Kingdom"):
    return dict(InvoiceNo=inv, StockCode=code, Description="x", Quantity=q, InvoiceDate=pd.Timestamp(date),
                UnitPrice=p, CustomerID=cust, Country=country)


def toy():
    rows = [
        tx("1", "A", 10, 10.0, "100.0", "2011-07-01 10:00"),   # GBP100
        tx("2", "A", 7, 10.0, "100.0", "2011-07-10 10:00"),    # GBP70
        tx("3", "A", 3, 10.0, "100.0", "2011-07-20 09:00"),    # GBP30  (latest purchase 20 July)
        tx("C4", "A", -1, 10.0, "100.0", "2011-07-25 09:00"),  # cancellation, must not change RFM
        tx("5", "POST", 1, 15.0, "100.0", "2011-07-26 09:00"), # non-merchandise
        tx("6", "A", 1, 5.0, "100.0", "2011-08-01 00:00"),     # exactly at cutoff -> excluded
        tx("7", "A", 1, 5.0, None, "2011-07-02 09:00"),        # missing customer
        tx("8", "A", 1, 5.0, "200.0", "2011-07-02 09:00", country="France"),
        tx("9", "A", 2, 5.0, "300.0", "2011-07-02 09:00"),
        tx("9", "A", 2, 5.0, "300.0", "2011-07-02 09:00"),     # exact duplicate
        tx("10", "A", 1, 0.0, "400.0", "2011-07-02 09:00"),    # zero price -> no valid purchase -> not eligible
    ]
    return L.classify_rows(pd.DataFrame(rows))


def test_brief_small_check():
    f = L.build_rfm(toy(), "2011-08-01").set_index("CustomerID")
    assert f.loc["100", "Recency"] == 12      # 20 July -> 1 Aug
    assert f.loc["100", "Frequency"] == 3
    assert f.loc["100", "Monetary"] == 200.0


def test_eligibility_and_exclusions():
    f = L.build_rfm(toy(), "2011-08-01")
    assert set(f.CustomerID) == {"100", "300"}
    assert f.set_index("CustomerID").loc["300", "Monetary"] == 10.0  # duplicate counted once


def test_no_future_leakage():
    d = toy()
    early = L.build_rfm(d, "2011-07-05")
    assert set(early.CustomerID) == {"100", "300"}
    assert early.set_index("CustomerID").loc["100", "Frequency"] == 1


def test_capacity():
    assert L.capacity(5) == 0 and L.capacity(1000) == 100 and L.capacity(5000) == 200 and L.capacity(2999) == 200 \
        and L.capacity(1999) == 199


def test_quotas_fill_and_cap():
    q = L.allocate_quotas({0: 3, 1: 500, 2: 500}, {0: 100.0, 1: 1.0, 2: 1.0}, 100)
    assert sum(q.values()) == 100 and q[0] == 3  # small group capped, places moved to others
    assert L.allocate_quotas({0: 2, 1: 2}, {0: 1, 1: 1}, 10) == {0: 2, 1: 2}


def test_policy_deterministic_unique():
    rng = np.random.default_rng(0)
    feat = pd.DataFrame({"CustomerID": [str(i) for i in range(1000, 1500)],
                         "Recency": rng.integers(0, 300, 500).astype(float),
                         "Frequency": rng.integers(1, 20, 500).astype(float),
                         "Monetary": np.round(rng.lognormal(6, 1, 500), 2)})
    lab = rng.integers(0, 4, 500)
    a = L.select_policy(feat, lab, 50, "hybrid", "composite")
    b = L.select_policy(feat.sample(frac=1, random_state=1), lab[feat.sample(frac=1, random_state=1).index], 50,
                        "hybrid", "composite")
    assert list(a.CustomerID) == list(b.CustomerID) and a.CustomerID.is_unique and len(a) == 50


def test_safe_ratio_zero():
    assert np.isnan(L.safe_ratio(5, 0))


def test_validation_failures():
    names = L.RFM_COLS
    for bad, msg in [(pd.DataFrame({"Recency": [1.0], "Frequency": [1.0]}), "schema"),
                     (pd.DataFrame({"Recency": [-1.0], "Frequency": [1.0], "Monetary": [5.0]}), "non-negative")]:
        try:
            L.validate_rfm_input(bad, names)
        except ValueError as e:
            assert msg in str(e)
        else:
            raise AssertionError("expected failure")


if __name__ == "__main__":
    for n, fn in list(globals().items()):
        if n.startswith("test_"):
            fn(); print("ok", n)
