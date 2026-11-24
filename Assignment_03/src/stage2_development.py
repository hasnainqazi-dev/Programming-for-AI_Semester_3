"""Stage 2 - development stage ONLY (features < 1 Aug 2011, evaluation on August 2011).
  python src/stage2_development.py explore
  python src/stage2_development.py deepdive <raw|log> <k>
Nothing here reads September data except through future_outcomes(DEV_CUTOFF, DEV_END) which stops at 1 Sep."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score

sys.path.insert(0, str(Path(__file__).parent))
import rfm_lib as L

SEEDS = [1, 10, 21, 42, 100]
KS = [2, 3, 4, 5, 6]
REPS = ["raw", "log"]
POLICY_SCHEMES = ["prop_size", "equal", "prop_value", "hybrid"]
POLICY_SCORES = ["monetary", "composite"]


def load():
    df = pd.read_pickle(L.INTERIM / "classified.pkl")
    feat = L.build_rfm(df, L.DEV_CUTOFF)
    outc = L.future_outcomes(df, feat["CustomerID"], L.DEV_CUTOFF, L.DEV_END)
    return df, feat, outc


def explore():
    df, feat, outc = load()
    B = L.capacity(len(feat))
    base = L.evaluate_list(L.select_baseline(feat, B)["CustomerID"], outc)
    rows, prof_rows = [], []
    for rep in REPS:
        for k in KS:
            X, sc, km, _ = L.fit_kmeans(feat, rep, k, seed=42, n_init=20)
            lab = km.labels_
            sizes = np.bincount(lab, minlength=k)
            sel = L.select_policy(feat, lab, B, "hybrid", "composite")
            ev = L.evaluate_list(sel["CustomerID"], outc)
            cov = L.coverage_metrics(sel, lab, k)
            rows.append(dict(representation=rep, k=k, n_customers=len(feat),
                             silhouette=silhouette_score(X, lab), davies_bouldin=davies_bouldin_score(X, lab),
                             inertia=km.inertia_, inertia_space=f"{rep}-scaled (compare only within same rep)",
                             sizes=";".join(map(str, sizes)), min_size=int(sizes.min()),
                             min_size_share=sizes.min() / len(feat),
                             dev_cluster_capture=ev["capture_share"], dev_cluster_repeat=ev["repeat_rate"],
                             dev_cluster_value_per_cust=ev["value_per_selected_gbp"],
                             dev_baseline_capture=base["capture_share"], dev_baseline_repeat=base["repeat_rate"],
                             dev_baseline_value_per_cust=base["value_per_selected_gbp"],
                             clusters_covered=cov["clusters_covered"]))
            p = L.profile_table(feat, lab)
            p.insert(0, "k", k); p.insert(0, "representation", rep)
            prof_rows.append(p)
    res = pd.DataFrame(rows)
    res.to_csv(L.REPORTS / "candidate_results.csv", index=False)
    pd.concat(prof_rows).to_csv(L.REPORTS / "profiles_all_candidates.csv", index=False)
    # silhouette / inertia figure
    fig, ax = plt.subplots(1, 3, figsize=(14, 4))
    for rep in REPS:
        r = res[res.representation == rep]
        ax[0].plot(r.k, r.silhouette, "o-", label=rep)
        ax[1].plot(r.k, r.inertia, "o-", label=rep)
        ax[2].plot(r.k, r.min_size_share, "o-", label=rep)
    ax[0].set_title("Silhouette (own scaled space)"); ax[1].set_title("Inertia (compare k within a line only)")
    ax[2].set_title("Smallest group share of customers")
    for a in ax: a.set_xlabel("k"); a.legend()
    fig.tight_layout(); fig.savefig(L.FIGS / "candidate_metrics.png", dpi=130); plt.close(fig)
    pd.set_option("display.width", 250)
    print(res.drop(columns=["inertia_space"]).round(4).to_string())
    print("N =", len(feat), "B =", B)


def deepdive(rep, k):
    df, feat, outc = load()
    B = L.capacity(len(feat))
    X, sc, km42, _ = L.fit_kmeans(feat, rep, k, seed=42, n_init=20)
    ref = km42.labels_
    # ---- seed stability (same customers, same order)
    rows = []
    for s in SEEDS:
        _, _, km, _ = L.fit_kmeans(feat, rep, k, seed=s, n_init=20)
        rows.append(dict(representation=rep, k=k, seed=s, ARI_vs_seed42=adjusted_rand_score(ref, km.labels_),
                         inertia=km.inertia_, silhouette=silhouette_score(X, km.labels_),
                         sizes=";".join(map(str, np.sort(np.bincount(km.labels_, minlength=k))[::-1]))))
    pd.DataFrame(rows).to_csv(L.REPORTS / "stability.csv", index=False)
    # ---- sensitivity: cap Monetary at 99th percentile of the dev feature table
    sens = []
    for cap in [None, 99.0, 95.0]:
        Xc, _, kmc, capv = L.fit_kmeans(feat, rep, k, seed=42, n_init=20, cap_pct=cap)
        lab = kmc.labels_
        sel = L.select_policy(feat, lab, B, "hybrid", "composite")
        ev = L.evaluate_list(sel["CustomerID"], outc)
        p = L.profile_table(feat, lab)
        sens.append(dict(cap_percentile=cap if cap else "none (extremes retained)", cap_value_gbp=capv,
                         ARI_vs_uncapped=adjusted_rand_score(ref, lab), silhouette=silhouette_score(Xc, lab),
                         sizes=";".join(map(str, np.sort(p["size"].to_numpy())[::-1])),
                         dev_capture=ev["capture_share"], dev_repeat=ev["repeat_rate"],
                         dev_value_per_cust=ev["value_per_selected_gbp"],
                         overlap_with_uncapped_list=len(set(sel.CustomerID) & set(
                             L.select_policy(feat, ref, B, "hybrid", "composite").CustomerID))))
    pd.DataFrame(sens).to_csv(L.REPORTS / "sensitivity.csv", index=False)
    # ---- profiles for preferred design
    prof = L.profile_table(feat, ref)
    names = L.label_clusters(prof)
    prof["label"] = prof["cluster"].map(names)
    prof.to_csv(L.REPORTS / f"profile_selected_{rep}_k{k}.csv", index=False)
    # ---- PCA display (k-Means itself is fitted on the scaled representation, NOT on PCA)
    pca = PCA(n_components=2, random_state=0).fit(X)
    Z = pca.transform(X)
    fig, ax = plt.subplots(figsize=(7, 5.5))
    for c in range(k):
        m = ref == c
        ax.scatter(Z[m, 0], Z[m, 1], s=8, alpha=.6, label=f"{c}: {names[c]} (n={m.sum()})")
    ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%})"); ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%})")
    ax.set_title(f"Dev cutoff 1 Aug 2011: k-Means (k={k}) fitted on {rep}-scaled RFM;\nPCA is for display only")
    ax.legend(fontsize=7, markerscale=2); fig.tight_layout(); fig.savefig(L.FIGS / "pca_selected.png", dpi=130); plt.close(fig)
    pd.Series({"pc1": pca.explained_variance_ratio_[0], "pc2": pca.explained_variance_ratio_[1],
               "total_2d": pca.explained_variance_ratio_.sum()}).to_json(L.REPORTS / "pca_explained_variance.json")
    # ---- policy grid (development outcomes = August purchases)
    base_sel = L.select_baseline(feat, B)
    grid = [dict(policy="baseline_top_monetary", scheme="-", score="monetary",
                 **L.evaluate_list(base_sel.CustomerID, outc), clusters_covered=int(pd.Series(ref[feat.CustomerID.isin(base_sel.CustomerID)]).nunique()), k=k)]
    for sch in POLICY_SCHEMES:
        for scr in POLICY_SCORES:
            sel = L.select_policy(feat, ref, B, sch, scr, names)
            assert sel.CustomerID.is_unique and len(sel) == B
            ev = L.evaluate_list(sel.CustomerID, outc)
            cov = L.coverage_metrics(sel, ref, k)
            grid.append(dict(policy=f"cluster_{sch}_{scr}", scheme=sch, score=scr, **ev,
                             clusters_covered=cov["clusters_covered"], k=k,
                             overlap_with_baseline=len(set(sel.CustomerID) & set(base_sel.CustomerID)),
                             per_cluster=";".join(f"{c}:{n}" for c, n in cov["per_cluster_selected"].items())))
    g = pd.DataFrame(grid)
    g.to_csv(L.REPORTS / "development_policy_comparison.csv", index=False)
    pd.set_option("display.width", 250)
    print("N", len(feat), "B", B)
    print(pd.read_csv(L.REPORTS / "stability.csv").round(4).to_string())
    print(pd.DataFrame(sens).round(4).to_string())
    print(prof.round(2).to_string())
    print(g.round(4).to_string())


if __name__ == "__main__":
    if sys.argv[1] == "explore":
        explore()
    else:
        deepdive(sys.argv[2], int(sys.argv[3]))
