"""Stage 1 - data audit, RFM tables at both cutoffs, manual checks. Run: python src/stage1_audit.py"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import rfm_lib as L


def run():
    for d in (L.REPORTS, L.FIGS, L.INTERIM):
        d.mkdir(parents=True, exist_ok=True)
    raw = L.load_raw()
    meta = {
        "file": L.RAW.name, "sha256": L.sha256(L.RAW),
        "download_date": (L.RAW.parent / "download_date.txt").read_text().strip()
        if (L.RAW.parent / "download_date.txt").exists() else "unknown",
        "rows": int(len(raw)), "dtypes": {c: str(t) for c, t in raw.dtypes.items()},
        "min_date": str(raw["InvoiceDate"].min()), "max_date": str(raw["InvoiceDate"].max()),
        "missing_by_column": raw.isna().sum().to_dict(),
    }
    df = L.classify_rows(raw)
    df.to_pickle(L.INTERIM / "classified.pkl")

    # ---- waterfall audit: each row counted once, under the first rule that applies
    order = ["1_non_UK", "2_missing_customer_id", "3_exact_duplicate", "4_cancellation_invoice",
             "5_non_merchandise_code", "6_nonpositive_qty_or_price", "kept"]
    rows, remaining_rows, remaining_val = [], len(df), df["LineValue"].sum()
    rows.append(dict(step="0_start (all rows)", rows_removed=0, value_removed_gbp=0.0,
                     rows_after=len(df), net_value_after_gbp=df["LineValue"].sum()))
    for r in order[:-1]:
        m = df["ExclusionReason"] == r
        remaining_rows -= int(m.sum())
        remaining_val -= df.loc[m, "LineValue"].sum()
        rows.append(dict(step=r, rows_removed=int(m.sum()), value_removed_gbp=float(df.loc[m, "LineValue"].sum()),
                         rows_after=remaining_rows, net_value_after_gbp=float(remaining_val)))
    audit = pd.DataFrame(rows)
    kept = df[df["ExclusionReason"] == "kept"]
    assert len(kept) == audit["rows_after"].iloc[-1], "waterfall does not reconcile"
    assert abs(kept["LineValue"].sum() - audit["net_value_after_gbp"].iloc[-1]) < 1e-6

    # ---- overlap evidence (a row can break several rules; counted once above)
    uk = df["Country"] == "United Kingdom"
    z = {
        "uk_rows": int(uk.sum()),
        "uk_missing_customer_rows": int((uk & df.flag_missing_id).sum()),
        "uk_missing_customer_value_gbp": float(df.loc[uk & df.flag_missing_id, "LineValue"].sum()),
        "uk_cancel_rows": int((uk & df.flag_cancel).sum()),
        "uk_cancel_value_gbp": float(df.loc[uk & df.flag_cancel, "LineValue"].sum()),
        "uk_cancel_rows_missing_id": int((uk & df.flag_cancel & df.flag_missing_id).sum()),
        "uk_zero_or_neg_qty_rows_non_cancel": int((uk & ~df.flag_cancel & (df.Quantity <= 0)).sum()),
        "uk_zero_price_rows": int((uk & (df.UnitPrice == 0)).sum()),
        "uk_negative_price_rows": int((uk & (df.UnitPrice < 0)).sum()),
        "uk_exact_duplicate_rows": int((uk & df.flag_dup).sum()),
        "uk_nonmerch_rows": int((df["ExclusionReason"] == "5_non_merchandise_code").sum()),
        "uk_valid_rows": int(len(kept)),
        "uk_valid_value_gbp": float(kept["LineValue"].sum()),
        "valid_line_value_p99.9": float(kept["LineValue"].quantile(0.999)),
        "valid_lines_above_p99.9": int((kept["LineValue"] > kept["LineValue"].quantile(0.999)).sum()),
        "valid_max_line_value": float(kept["LineValue"].max()),
        "kept_invoice_starting_C": int(kept["InvoiceNo"].str.upper().str.startswith("C").sum()),
        "kept_date_range": [str(kept.InvoiceDate.min()), str(kept.InvoiceDate.max())],
    }
    big = kept.nlargest(10, "LineValue")[["InvoiceNo", "StockCode", "Description", "Quantity", "UnitPrice",
                                          "CustomerID", "LineValue", "InvoiceDate"]]
    big.to_csv(L.REPORTS / "largest_lines.csv", index=False)
    audit.to_csv(L.REPORTS / "audit.csv", index=False)
    pd.Series({**meta, **z}, dtype=object).to_json(L.REPORTS / "audit_summary.json", indent=2, default_handler=str)
    L.cancellations_audit(df).to_csv(L.REPORTS / "cancellations_audit.csv", index=False)

    # ---- RFM tables at both cutoffs
    out = {}
    for name, cut in [("dev_2011-08-01", L.DEV_CUTOFF), ("final_2011-09-01", L.FINAL_CUTOFF)]:
        f = L.build_rfm(df, cut)
        f.to_csv(L.REPORTS / f"rfm_{name}.csv", index=False)
        out[name] = f
        print(name, "eligible N =", len(f), "B =", L.capacity(len(f)))

    # ---- summary plots: skewed features + extremes (dev cutoff)
    f = out["dev_2011-08-01"]
    fig, ax = plt.subplots(2, 3, figsize=(13, 7))
    for j, c in enumerate(L.RFM_COLS):
        ax[0, j].hist(f[c], bins=50, color="#4C72B0")
        ax[0, j].set_title(f"{c} (raw), skew={f[c].skew():.1f}")
        ax[1, j].hist(np.log1p(f[c]), bins=50, color="#55A868")
        ax[1, j].set_title(f"log1p({c}), skew={np.log1p(f[c]).skew():.1f}")
    ax[0, 2].set_xlabel("GBP"); ax[0, 0].set_xlabel("days"); ax[0, 1].set_xlabel("invoices")
    fig.suptitle("RFM at 1 Aug 2011 cutoff: raw (top) vs log1p (bottom)")
    fig.tight_layout(); fig.savefig(L.FIGS / "rfm_distributions.png", dpi=130); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.boxplot([f[c] / f[c].median() for c in L.RFM_COLS], tick_labels=L.RFM_COLS, showfliers=True)
    ax.set_yscale("log"); ax.set_ylabel("value / median (log axis)"); ax.set_title("Extreme values in RFM (dev)")
    fig.tight_layout(); fig.savefig(L.FIGS / "rfm_extremes_boxplot.png", dpi=130); plt.close(fig)
    q = f["Monetary"].quantile([.5, .9, .99, 1]).to_dict()
    top10 = f.nlargest(max(1, int(0.01 * len(f))), "Monetary")["Monetary"].sum() / f["Monetary"].sum()
    json.dump({"monetary_quantiles": q, "top1pct_share_of_monetary": top10,
               "skew": {c: float(f[c].skew()) for c in L.RFM_COLS}},
              open(L.REPORTS / "dev_skew_summary.json", "w"), indent=2)

    # ---- manual checks: customers chosen by rule, printed with their raw lines
    chk = manual_checks(df)
    return audit, z, meta, chk


def manual_checks(df, cutoff=L.DEV_CUTOFF):
    """Pick (a) a customer with a cancellation and (b) a plain customer with 3-5 purchase invoices.
    Re-derive R, F, M by hand-style code (explicit loops over invoices) and compare with build_rfm."""
    feat = L.build_rfm(df, cutoff).set_index("CustomerID")
    pre = df[df["InvoiceDate"] < cutoff]
    cancel_c = pre[pre.flag_cancel & pre.CustomerID.notna() & (pre.Country == "United Kingdom")]["CustomerID"].value_counts()
    cand_a = [c for c in cancel_c.index if c in feat.index and 2 <= feat.loc[c, "Frequency"] <= 4][:1]
    cand_b = [c for c in feat.index if 3 <= feat.loc[c, "Frequency"] <= 4 and c not in set(cancel_c.index)][:1]
    results = []
    for tag, cid in [("with_cancellation", cand_a[0]), ("plain", cand_b[0])]:
        h = pre[pre.CustomerID == cid].sort_values("InvoiceDate")
        h.to_csv(L.REPORTS / f"manual_check_{tag}_{cid}_history.csv", index=False)
        # manual rule: not C-invoice, qty>0, price>0, not non-merch code; exact duplicate lines count once
        hd = h.drop_duplicates(subset=["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
                                       "UnitPrice", "CustomerID", "Country"])
        invs, total, last = set(), 0.0, None
        for r in hd.itertuples():
            ok = (not r.InvoiceNo.upper().startswith("C")) and r.Quantity > 0 and r.UnitPrice > 0 \
                and r.StockCode.upper() not in {c.upper() for c in L.NON_MERCH_CODES} and r.Country == "United Kingdom"
            if ok:
                invs.add(r.InvoiceNo); total += r.Quantity * r.UnitPrice
                last = r.InvoiceDate if last is None or r.InvoiceDate > last else last
        man = dict(CustomerID=cid, check=tag, manual_F=len(invs), manual_M=round(total, 2),
                   manual_R=float((pd.Timestamp(cutoff) - last.normalize()).days),
                   cancel_lines=int(h.flag_cancel.sum()), cancel_value_gbp=float(h.loc[h.flag_cancel, "LineValue"].sum()),
                   func_F=float(feat.loc[cid, "Frequency"]), func_M=round(float(feat.loc[cid, "Monetary"]), 2),
                   func_R=float(feat.loc[cid, "Recency"]))
        man["match"] = (man["manual_F"] == man["func_F"]) and abs(man["manual_M"] - man["func_M"]) < 0.01 \
            and man["manual_R"] == man["func_R"]
        assert man["match"], man
        results.append(man)
    pd.DataFrame(results).to_csv(L.REPORTS / "manual_checks.csv", index=False)
    return results


if __name__ == "__main__":
    audit, z, meta, chk = run()
    print(audit.to_string())
    print(json.dumps(z, indent=1, default=str))
    print(pd.DataFrame(chk).to_string())
