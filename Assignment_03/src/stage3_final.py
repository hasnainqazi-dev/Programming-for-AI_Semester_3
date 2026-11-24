"""Stage 3 - FINAL assessment with the FROZEN procedure (src/selection_config.json, committed to Git first).
  python src/stage3_final.py lists      # refit on features < 1 Sep, save both lists, bundle. Never reads September purchases.
  python src/stage3_final.py outcomes   # only now compute September outcomes
  python src/stage3_final.py verify     # reload / schema / capacity / invalid-input checks
"""
import hashlib
import json
import platform
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

sys.path.insert(0, str(Path(__file__).parent))
import rfm_lib as L

CFG = json.loads((Path(__file__).parent / "selection_config.json").read_text())
BUNDLE = L.MODELS / "rfm_kmeans_bundle.joblib"
LISTS = L.REPORTS / "lists"


def md5(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def make_lists():
    L.MODELS.mkdir(exist_ok=True); LISTS.mkdir(parents=True, exist_ok=True)
    df = pd.read_pickle(L.INTERIM / "classified.pkl")
    # features use only rows < cutoff; build_rfm asserts it. Outcome data is NOT touched in this function.
    feat = L.build_rfm(df, L.FINAL_CUTOFF)
    N = len(feat); B = L.capacity(N)
    X, sc, km, _ = L.fit_kmeans(feat, CFG["representation"], CFG["k"], seed=CFG["seed"], n_init=CFG["n_init"])
    lab = km.labels_
    prof = L.profile_table(feat, lab); names = L.label_clusters(prof); prof["label"] = prof.cluster.map(names)
    prof.to_csv(L.REPORTS / "final_profiles.csv", index=False)
    sel = L.select_policy(feat, lab, B, CFG["allocation_scheme"], CFG["priority_score"], names)
    base = L.select_baseline(feat, B)
    for s in (sel, base):
        assert s.CustomerID.is_unique and len(s) == B and (s.list_rank == np.arange(1, B + 1)).all()
        assert set(s.CustomerID) <= set(feat.CustomerID)
    assert 2.0 * len(sel) <= 400
    sel.to_csv(LISTS / "selected_policy_list_2011-09-01.csv", index=False)
    base.to_csv(LISTS / "baseline_list_2011-09-01.csv", index=False)
    feat.assign(cluster=lab).to_csv(L.REPORTS / "final_customer_clusters.csv", index=False)
    bundle = dict(
        scaler=sc, kmeans=km, feature_names=list(L.RFM_COLS), representation=CFG["representation"], k=CFG["k"],
        cutoff=str(L.FINAL_CUTOFF.date()), cluster_labels=names,
        definitions={"Recency": "calendar days from latest valid purchase date to cutoff (days)",
                     "Frequency": "number of distinct valid purchase invoices (count)",
                     "Monetary": "sum of Quantity*UnitPrice of valid positive purchase lines (GBP), cancellations not netted"},
        eligibility="UK, identified CustomerID, >=1 valid positive purchase before cutoff; valid = Qty>0, UnitPrice>0, "
                    "invoice not starting with C, merchandise stock code, not exact duplicate",
        ranking_policy=dict(scheme=CFG["allocation_scheme"], priority=CFG["priority_score"],
                            tie_break="CustomerID ascending", capacity="min(200, floor(0.10*N))", cost_per_contact_gbp=2),
        monetary_cap=None, seed=CFG["seed"], n_init=CFG["n_init"], n_customers=N, capacity_B=B,
        source=dict(dataset="UCI Online Retail DOI 10.24432/C5BW33 (CC BY 4.0)", file_sha256=L.sha256(L.RAW)),
        libraries=dict(python=platform.python_version(), scikit_learn=sklearn.__version__, pandas=pd.__version__,
                       numpy=np.__version__, joblib=joblib.__version__),
    )
    joblib.dump(bundle, BUNDLE)
    hashes = {p.name: md5(p) for p in LISTS.glob("*.csv")}
    (L.REPORTS / "lists_sha256.json").write_text(json.dumps(hashes, indent=2))
    print("N", N, "B", B, "list hashes", hashes)


def outcomes():
    # guard: lists must exist and be unchanged since creation
    rec = json.loads((L.REPORTS / "lists_sha256.json").read_text())
    for name, h in rec.items():
        assert md5(LISTS / name) == h, f"{name} changed after creation"
    df = pd.read_pickle(L.INTERIM / "classified.pkl")
    feat = pd.read_csv(L.REPORTS / "final_customer_clusters.csv", dtype={"CustomerID": str})
    sel = pd.read_csv(LISTS / "selected_policy_list_2011-09-01.csv", dtype={"CustomerID": str})
    base = pd.read_csv(LISTS / "baseline_list_2011-09-01.csv", dtype={"CustomerID": str})
    out = L.future_outcomes(df, feat.CustomerID, L.FINAL_CUTOFF, L.FINAL_END)
    # denominator is the eligible cohort (known before 1 Sep); first-time Sept customers are not in `feat`
    assert set(out.CustomerID) == set(feat.CustomerID)
    k = CFG["k"]
    rows = []
    for name, lst in [("selected_cluster_policy", sel), ("baseline_top_monetary", base)]:
        ev = L.evaluate_list(lst.CustomerID, out)
        cl = feat.set_index("CustomerID").loc[lst.CustomerID, "cluster"].value_counts()
        ev.update(policy=name, clusters_covered=int(cl.size), k=k, cluster_coverage=cl.size / k,
                  per_cluster_selected=";".join(f"{c}:{int(cl.get(c, 0))}" for c in range(k)),
                  eligible_N=len(feat), B=L.capacity(len(feat)))
        rows.append(ev)
    res = pd.DataFrame(rows)
    cols = ["policy", "n_selected", "cost_gbp", "repeat_rate", "value_per_selected_gbp", "capture_share",
            "selected_value_gbp", "cohort_value_gbp", "cohort_repeat_rate", "clusters_covered", "k",
            "cluster_coverage", "per_cluster_selected", "eligible_N", "B"]
    res[cols].to_csv(L.REPORTS / "final_outcomes.csv", index=False)
    # extra context (descriptive only): how many of each list's customers are shared, per-cluster cohort spend
    shared = set(sel.CustomerID) & set(base.CustomerID)
    only_sel = out[out.CustomerID.isin(set(sel.CustomerID) - shared)]
    only_base = out[out.CustomerID.isin(set(base.CustomerID) - shared)]
    ctx = dict(shared=len(shared), only_selected=len(only_sel), only_baseline=len(only_base),
               only_selected_value=float(only_sel.next_value.sum()), only_baseline_value=float(only_base.next_value.sum()),
               only_selected_repeat=float((only_sel.next_invoices > 0).mean()) if len(only_sel) else float("nan"),
               only_baseline_repeat=float((only_base.next_invoices > 0).mean()) if len(only_base) else float("nan"))
    (L.REPORTS / "final_overlap.json").write_text(json.dumps(ctx, indent=2))
    pd.set_option("display.width", 250)
    print(res[cols].round(4).T.to_string()); print(ctx)


def verify():
    out = []
    b = joblib.load(BUNDLE)  # trusted file produced by this project
    feat = pd.read_csv(L.REPORTS / "final_customer_clusters.csv", dtype={"CustomerID": str})
    X = feat[b["feature_names"]]
    re_assign = L.assign_new(b, X)
    same = bool((re_assign == feat["cluster"].to_numpy()).all())
    out.append(f"reload reproduces cluster assignments for all {len(feat)} final customers: {same}")
    assert same
    one = pd.DataFrame([{"Recency": 10.0, "Frequency": 5.0, "Monetary": 1500.0}])
    out.append(f"new customer R=10,F=5,M=1500 -> cluster {int(L.assign_new(b, one)[0])} ({b['cluster_labels'][int(L.assign_new(b, one)[0])]}) without retraining")
    sel = pd.read_csv(LISTS / "selected_policy_list_2011-09-01.csv", dtype={"CustomerID": str})
    base = pd.read_csv(LISTS / "baseline_list_2011-09-01.csv", dtype={"CustomerID": str})
    B = b["capacity_B"]
    for nm, s in [("selected", sel), ("baseline", base)]:
        assert len(s) == B and s.CustomerID.is_unique and set(s.CustomerID) <= set(feat.CustomerID)
        assert 2 * len(s) <= 400
        out.append(f"{nm} list: {len(s)} unique eligible customers = B ({B}); cost GBP {2*len(s)} <= 400")
    df = pd.read_pickle(L.INTERIM / "classified.pkl")
    f2 = L.build_rfm(df, L.FINAL_CUTOFF)  # asserts all transactions < cutoff
    assert np.allclose(f2.set_index("CustomerID").loc[feat.CustomerID, L.RFM_COLS].to_numpy(), X.to_numpy())
    out.append("features recomputed from transactions < 2011-09-01 match saved table; no future rows used")
    # same list on repeat
    again = L.select_policy(f2, b["kmeans"].labels_[pd.Index(feat.CustomerID).get_indexer(f2.CustomerID)], B,
                            b["ranking_policy"]["scheme"], b["ranking_policy"]["priority"])
    assert list(again.CustomerID) == list(sel.CustomerID)
    out.append("ranked list reproduces identically on repeat")
    for name, bad in [("missing feature (Monetary absent)", pd.DataFrame({"Recency": [5.0], "Frequency": [2.0]})),
                      ("negative Recency", pd.DataFrame([{"Recency": -3.0, "Frequency": 2.0, "Monetary": 50.0}])),
                      ("wrong column order", pd.DataFrame([{"Monetary": 50.0, "Recency": 3.0, "Frequency": 2.0}])),
                      ("NaN value", pd.DataFrame([{"Recency": np.nan, "Frequency": 2.0, "Monetary": 50.0}]))]:
        try:
            L.assign_new(b, bad)
            out.append(f"FAIL: {name} accepted"); raise AssertionError(name)
        except ValueError as e:
            out.append(f"expected validation failure [{name}]: {e}")
    (L.REPORTS / "verification_output.txt").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    {"lists": make_lists, "outcomes": outcomes, "verify": verify}[sys.argv[1]]()
