"""Reusable code for Assignment 3: UK Online Retail RFM segmentation and contact policy.

Every function that builds features takes an explicit cutoff and only sees rows with
InvoiceDate < cutoff (midnight at the start of that date) -> no information leakage.
"""
from __future__ import annotations

import hashlib
import math
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "Online Retail.xlsx"
INTERIM = ROOT / "data" / "interim"
REPORTS = ROOT / "reports"
FIGS = ROOT / "figures"
MODELS = ROOT / "models"

RFM_COLS = ["Recency", "Frequency", "Monetary"]
# Stock codes that are fees/postage/adjustments, not merchandise (found by inspecting the file).
NON_MERCH_CODES = {"POST", "D", "M", "BANK CHARGES", "DOT", "CRUK", "AMAZONFEE", "S", "B", "C2", "PADS", "m"}

DEV_CUTOFF = pd.Timestamp("2011-08-01")
DEV_END = pd.Timestamp("2011-09-01")
FINAL_CUTOFF = pd.Timestamp("2011-09-01")
FINAL_END = pd.Timestamp("2011-10-01")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------------------- data loading
def load_raw(use_cache: bool = True) -> pd.DataFrame:
    """Read the unchanged Excel file; identifiers are kept as strings."""
    INTERIM.mkdir(parents=True, exist_ok=True)
    cache = INTERIM / "raw.pkl"
    if use_cache and cache.exists() and cache.stat().st_mtime >= RAW.stat().st_mtime:
        return pickle.loads(cache.read_bytes())
    df = pd.read_excel(RAW, dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    cache.write_bytes(pickle.dumps(df))
    return df


def _clean_id(s: pd.Series) -> pd.Series:
    # Excel stores IDs like 17850.0 -> "17850"
    return s.astype("string").str.replace(r"\.0$", "", regex=True)


def classify_rows(raw: pd.DataFrame) -> pd.DataFrame:
    """Add LineValue and ONE exclusion reason per row (first rule in the waterfall that applies)."""
    df = raw.copy()
    df["CustomerID"] = _clean_id(df["CustomerID"])
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)
    df["LineValue"] = df["Quantity"] * df["UnitPrice"]
    dup = df.duplicated(keep="first")  # exact duplicates of all 8 original columns
    reason = pd.Series("kept", index=df.index, dtype=object)
    # waterfall: assign in reverse priority so that the highest-priority rule wins
    steps = [
        ("6_nonpositive_qty_or_price", (df["Quantity"] <= 0) | (df["UnitPrice"] <= 0)),
        ("5_non_merchandise_code", df["StockCode"].str.upper().isin({c.upper() for c in NON_MERCH_CODES})
         | df["StockCode"].str.match(r"^(gift_|DCGS)", case=False, na=False)),
        ("4_cancellation_invoice", df["InvoiceNo"].str.upper().str.startswith("C")),
        ("3_exact_duplicate", dup),
        ("2_missing_customer_id", df["CustomerID"].isna()),
        ("1_non_UK", df["Country"] != "United Kingdom"),
    ]
    for name, mask in steps:
        reason[mask] = name
    df["ExclusionReason"] = reason
    # Flags (a row may satisfy several rules; flags are for information, the reason column is for counting)
    df["flag_cancel"] = df["InvoiceNo"].str.upper().str.startswith("C")
    df["flag_dup"] = dup
    df["flag_missing_id"] = df["CustomerID"].isna()
    return df.sort_values("InvoiceDate", kind="stable").reset_index(drop=True)


def valid_purchases(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["ExclusionReason"] == "kept"]


def cancellations_audit(df: pd.DataFrame) -> pd.DataFrame:
    """Separate audit record: UK cancellation / return lines (never silently dropped)."""
    uk = df[df["Country"] == "United Kingdom"]
    return uk[uk["flag_cancel"]][["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
                                  "UnitPrice", "CustomerID", "LineValue"]]


# --------------------------------------------------------------------------- features
def build_rfm(df: pd.DataFrame, cutoff) -> pd.DataFrame:
    """One row per CustomerID, from valid positive purchases dated strictly before `cutoff`.

    Recency   = days from the customer's latest purchase to the cutoff (float days, GBP-free)
    Frequency = number of distinct purchase invoices
    Monetary  = sum of Quantity*UnitPrice over valid purchase lines (GBP, cancellations NOT netted)
    """
    cutoff = pd.Timestamp(cutoff)
    v = valid_purchases(df)
    v = v[v["InvoiceDate"] < cutoff]
    g = v.groupby("CustomerID")
    out = pd.DataFrame({
        # calendar-day difference: latest purchase date (midnight) -> cutoff (brief: 20 July -> 1 Aug = 12 days)
        "Recency": (cutoff - g["InvoiceDate"].max().dt.normalize()).dt.days.astype(float),
        "Frequency": g["InvoiceNo"].nunique().astype(float),
        "Monetary": g["LineValue"].sum(),
    })
    out.index.name = "CustomerID"
    out = out.reset_index()
    out["CustomerID"] = out["CustomerID"].astype(str)
    _assert_rfm(out, v, cutoff)
    return out


def _assert_rfm(feat: pd.DataFrame, v: pd.DataFrame, cutoff: pd.Timestamp) -> None:
    assert feat["CustomerID"].is_unique, "duplicate customer rows"
    assert (v["InvoiceDate"] < cutoff).all(), "transaction on/after cutoff used"
    vals = feat[RFM_COLS].to_numpy(dtype=float)
    assert np.isfinite(vals).all() and (vals >= 0).all(), "RFM must be finite and non-negative"


def returns_by_customer(df: pd.DataFrame, cutoff) -> pd.DataFrame:
    """Audit-only: cancellation value per customer before cutoff (not part of RFM)."""
    c = df[(df["flag_cancel"]) & (df["Country"] == "United Kingdom") & (df["InvoiceDate"] < pd.Timestamp(cutoff))]
    c = c[c["CustomerID"].notna()]
    return c.groupby("CustomerID").agg(cancel_invoices=("InvoiceNo", "nunique"),
                                       cancel_value_gbp=("LineValue", "sum")).reset_index()


def future_outcomes(df: pd.DataFrame, eligible_ids, start, end) -> pd.DataFrame:
    """Per eligible customer: valid positive invoices and value in [start, end). Eligible = known before start."""
    v = valid_purchases(df)
    v = v[(v["InvoiceDate"] >= pd.Timestamp(start)) & (v["InvoiceDate"] < pd.Timestamp(end))]
    g = v.groupby("CustomerID").agg(next_invoices=("InvoiceNo", "nunique"), next_value=("LineValue", "sum"))
    out = pd.DataFrame({"CustomerID": list(eligible_ids)}).merge(g, how="left", left_on="CustomerID",
                                                                 right_index=True)
    out[["next_invoices", "next_value"]] = out[["next_invoices", "next_value"]].fillna(0.0)
    return out


def capacity(n_eligible: int) -> int:
    return min(200, math.floor(0.10 * n_eligible))


# --------------------------------------------------------------------------- representations / clustering
def transform_matrix(feat: pd.DataFrame, rep: str, cap_pct: float | None = None):
    """Return (X_scaled, scaler, pre_info). rep in {'raw','log'}; scaler is fitted on THIS feature table."""
    X = feat[RFM_COLS].to_numpy(dtype=float).copy()
    caps = None
    if cap_pct is not None:  # winsorise Monetary at a percentile of this same table
        caps = float(np.percentile(X[:, 2], cap_pct))
        X[:, 2] = np.minimum(X[:, 2], caps)
    if rep == "log":
        X = np.log1p(X)
    elif rep != "raw":
        raise ValueError(rep)
    sc = StandardScaler().fit(X)
    return sc.transform(X), sc, caps


def fit_kmeans(feat, rep, k, seed=42, n_init=20, cap_pct=None):
    X, sc, caps = transform_matrix(feat, rep, cap_pct)
    km = KMeans(n_clusters=k, random_state=seed, n_init=n_init).fit(X)
    return X, sc, km, caps


def profile_table(feat: pd.DataFrame, labels) -> pd.DataFrame:
    """Cluster profiles in ORIGINAL units (mean and median)."""
    d = feat[RFM_COLS].copy()
    d["cluster"] = labels
    g = d.groupby("cluster")
    p = g.agg(size=("Recency", "size"),
              R_mean=("Recency", "mean"), R_median=("Recency", "median"),
              F_mean=("Frequency", "mean"), F_median=("Frequency", "median"),
              M_mean=("Monetary", "mean"), M_median=("Monetary", "median"),
              M_total=("Monetary", "sum"))
    p["M_share"] = p["M_total"] / p["M_total"].sum()
    return p.reset_index()


def label_clusters(prof: pd.DataFrame) -> dict[int, str]:
    """Plain-language labels from median profile (for account managers and for the 'reason' text)."""
    labs = {}
    med_m = prof["M_median"].rank(ascending=False, method="first")
    for _, r in prof.iterrows():
        c = int(r["cluster"])
        spend = {1: "top-spend"}.get(int(med_m[r.name]), "mid-spend" if med_m[r.name] < len(prof) else "low-spend")
        recent = "recent" if r["R_median"] <= 60 else ("lapsing" if r["R_median"] <= 150 else "dormant")
        freq = "frequent" if r["F_median"] >= 4 else "occasional"
        labs[c] = f"{spend}/{recent}/{freq}"
    return labs


# --------------------------------------------------------------------------- contact policy
def priority_score(feat: pd.DataFrame, kind: str) -> pd.Series:
    """Contact priority (higher = contact first). Computed only from features at the cutoff."""
    if kind == "monetary":
        return feat["Monetary"].astype(float)
    if kind == "composite":
        pr = lambda s: s.rank(pct=True, method="average")
        return 0.5 * pr(feat["Monetary"]) + 0.3 * pr(feat["Frequency"]) + 0.2 * pr(-feat["Recency"])
    raise ValueError(kind)


def allocate_quotas(sizes: dict[int, int], weights: dict[int, float], B: int) -> dict[int, int]:
    """Largest-remainder allocation of B places in proportion to `weights`, capped at group size.
    Places a capped (small) group cannot use are redistributed to the other groups by weight.
    Ties between remainders are broken by cluster id (deterministic)."""
    quota = {c: 0 for c in sizes}
    remaining = min(B, sum(sizes.values()))
    open_c = {c for c in sizes if sizes[c] > 0}
    while remaining > 0 and open_c:
        wsum = sum(weights[c] for c in open_c)
        raw = {c: remaining * (weights[c] / wsum if wsum > 0 else 1 / len(open_c)) for c in open_c}
        # cap by remaining capacity of each group
        base = {c: min(int(math.floor(raw[c])), sizes[c] - quota[c]) for c in open_c}
        used = sum(base.values())
        left = remaining - used
        order = sorted(open_c, key=lambda c: (-(raw[c] - math.floor(raw[c])), c))
        for c in order:
            if left <= 0:
                break
            if quota[c] + base[c] < sizes[c]:
                base[c] += 1
                left -= 1
        for c in open_c:
            quota[c] += base[c]
        remaining = B - sum(quota.values())
        open_c = {c for c in open_c if quota[c] < sizes[c]}
    return quota


def cluster_weights(feat: pd.DataFrame, labels, scheme: str) -> tuple[dict, dict]:
    d = feat.assign(cluster=labels)
    g = d.groupby("cluster")
    sizes = g.size().to_dict()
    size_w = {c: float(n) for c, n in sizes.items()}
    val_w = g["Monetary"].sum().to_dict()
    if scheme == "prop_size":
        w = size_w
    elif scheme == "equal":
        w = {c: 1.0 for c in sizes}
    elif scheme == "prop_value":
        w = val_w
    elif scheme == "hybrid":  # half by head-count share, half by spend share
        ts, tv = sum(size_w.values()), sum(val_w.values())
        w = {c: 0.5 * size_w[c] / ts + 0.5 * val_w[c] / tv for c in sizes}
    else:
        raise ValueError(scheme)
    return sizes, w


def select_policy(feat, labels, B, scheme="hybrid", score="composite", names=None) -> pd.DataFrame:
    """Cluster-based list: quotas per cluster, rank inside cluster by priority (desc), ties by CustomerID (asc)."""
    sizes, w = cluster_weights(feat, labels, scheme)
    quota = allocate_quotas(sizes, w, B)
    d = feat.copy()
    d["cluster"] = np.asarray(labels)
    d["priority"] = priority_score(d, score).to_numpy()
    d["_idn"] = d["CustomerID"].astype(int)
    d = d.sort_values(["cluster", "priority", "_idn"], ascending=[True, False, True])
    d["rank_in_cluster"] = d.groupby("cluster").cumcount() + 1
    sel = d[d["rank_in_cluster"] <= d["cluster"].map(quota)].copy()
    # global order: by priority desc then id
    sel = sel.sort_values(["priority", "_idn"], ascending=[False, True]).reset_index(drop=True)
    sel["list_rank"] = np.arange(1, len(sel) + 1)
    sel["quota_of_cluster"] = sel["cluster"].map(quota)
    nm = names or {}
    sel["reason"] = [
        f"cluster {r.cluster} ({nm.get(r.cluster, '')}); rank {r.rank_in_cluster} of quota {r.quota_of_cluster}; "
        f"priority={r.priority:.3f}; R={r.Recency:.0f}d F={r.Frequency:.0f} M=GBP{r.Monetary:,.0f}"
        for r in sel.itertuples()
    ]
    return sel.drop(columns="_idn")


def select_baseline(feat, B) -> pd.DataFrame:
    d = feat.copy()
    d["_idn"] = d["CustomerID"].astype(int)
    sel = d.sort_values(["Monetary", "_idn"], ascending=[False, True]).head(B).reset_index(drop=True)
    sel["list_rank"] = np.arange(1, len(sel) + 1)
    sel["reason"] = [f"top-{B} past Monetary (GBP{m:,.0f}); R={r:.0f}d F={f:.0f}"
                     for m, r, f in zip(sel["Monetary"], sel["Recency"], sel["Frequency"])]
    return sel.drop(columns="_idn")


# --------------------------------------------------------------------------- evaluation
def safe_ratio(num, den):
    """Return NaN (never 0 or inf) when the denominator is zero."""
    return float(num) / float(den) if den and float(den) > 0 else float("nan")


def evaluate_list(sel_ids, outcomes: pd.DataFrame) -> dict:
    """outcomes covers ALL eligible customers (cohort). Measures use that cohort as denominator."""
    s = outcomes[outcomes["CustomerID"].isin(set(sel_ids))]
    n = len(s)
    total_val = outcomes["next_value"].sum()
    return {
        "n_selected": n,
        "repeat_rate": safe_ratio((s["next_invoices"] > 0).sum(), n),
        "value_per_selected_gbp": safe_ratio(s["next_value"].sum(), n),
        "capture_share": safe_ratio(s["next_value"].sum(), total_val),
        "selected_value_gbp": float(s["next_value"].sum()),
        "cohort_value_gbp": float(total_val),
        "cohort_repeat_rate": safe_ratio((outcomes["next_invoices"] > 0).sum(), len(outcomes)),
        "cost_gbp": 2.0 * n,
    }


def coverage_metrics(sel: pd.DataFrame, labels_all, k: int) -> dict:
    """Coverage = share of the k customer groups that receive at least one contact (+ smallest group's share)."""
    counts = sel["cluster"].value_counts().to_dict()
    return {"clusters_covered": len(counts), "k": k, "cluster_coverage": len(counts) / k,
            "per_cluster_selected": {int(c): int(counts.get(c, 0)) for c in range(k)}}


# --------------------------------------------------------------------------- saved model use
def validate_rfm_input(X: pd.DataFrame, feature_names: list[str]) -> None:
    if list(X.columns) != list(feature_names):
        missing = [c for c in feature_names if c not in X.columns]
        raise ValueError(f"Feature schema mismatch. expected {feature_names}, got {list(X.columns)}; missing={missing}. "
                         "Columns are NOT reordered or filled silently.")
    arr = X.to_numpy(dtype=float)
    if not np.isfinite(arr).all():
        raise ValueError("RFM values must be finite (no NaN/inf); missing values are rejected, not imputed.")
    if (arr < 0).any():
        raise ValueError("RFM values must be non-negative (e.g. Recency cannot be negative).")


def assign_new(bundle: dict, X: pd.DataFrame) -> np.ndarray:
    """Place new customers in the EXISTING clusters (no retraining). Applies the saved log step + fitted scaler."""
    validate_rfm_input(X, bundle["feature_names"])
    arr = X.to_numpy(dtype=float)
    if bundle["representation"] == "log":
        arr = np.log1p(arr)
    if bundle.get("monetary_cap") is not None:
        raise NotImplementedError("capped bundles not used")
    return bundle["kmeans"].predict(bundle["scaler"].transform(arr))
