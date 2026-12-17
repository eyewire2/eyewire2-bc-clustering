"""Fig. 3: out-of-fold performance of the BC type classifier behind the sheet's "Cell Type (machine)",
redrawn compactly from log/BC_classifier_2026-12-15-11h.csv. The same run as
V:\\data\\Eyewire2\\database-exports\\clf_bcs\\classifier_report_2026-12-15.pdf (n=39,685, accuracy 0.962).

    uv run python scripts/plot_classifier_report.py   # -> docs/fig3_classifier.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "log" / "BC_classifier_2026-12-15-11h.csv"
OUT = ROOT / "docs" / "fig3_classifier.png"
ORDER = ["t1", "t2", "t3a", "t3b", "t4", "GluMI", "t5o", "t5t", "t5i", "XBC", "t6", "t7", "t8", "t9", "RBC"]


def main():
    d = pd.read_csv(CSV, dtype={"celltype": str, "celltype_pred": str}, keep_default_na=False)
    o = d[d["celltype_oof"]]
    y, p, prob = o["celltype"], o["celltype_pred"], o["celltype_pred_prob"].to_numpy()
    acc = (y == p).mean()
    cm = pd.crosstab(y, p).reindex(index=ORDER, columns=ORDER, fill_value=0)
    rec = np.diag(cm) / cm.sum(1)
    prec = np.diag(cm) / cm.sum(0).replace(0, np.nan)
    f1 = 2 * prec * rec / (prec + rec)

    fig = plt.figure(figsize=(15, 5.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.25, 0.8, 0.8], wspace=0.35)

    ax = fig.add_subplot(gs[0])   # confusion matrix, row-normalised, counts written in
    frac = cm.div(cm.sum(1), axis=0)
    ax.imshow(frac, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(ORDER)):
        for j in range(len(ORDER)):
            v = cm.iat[i, j]
            if v:
                ax.text(j, i, f"{v}", ha="center", va="center", fontsize=6.5 if v < 10000 else 5.5,
                        color="white" if frac.iat[i, j] > 0.5 else "#333333")
    ax.set_xticks(range(len(ORDER)), ORDER, rotation=90)
    ax.set_yticks(range(len(ORDER)), ORDER)
    ax.set(xlabel="predicted", ylabel="label", title=f"Confusion (out-of-fold, n={len(o):,}, accuracy {acc:.3f})")
    ax.tick_params(length=0)

    ax = fig.add_subplot(gs[1])   # per-class scores, with support
    yy = np.arange(len(ORDER))
    for vals, c, lab in [(prec, "C0", "precision"), (rec, "C1", "recall"), (f1, "k", "F1")]:
        ax.plot(vals, yy, "o" if lab != "F1" else "|", color=c, ms=6 if lab != "F1" else 12, label=lab)
    for k, t in enumerate(ORDER):
        ax.text(1.005, k, f"n={int(cm.loc[t].sum()):,}", va="center", fontsize=7, color="#666666",
                transform=ax.get_yaxis_transform())
    ax.set_yticks(yy, ORDER)
    ax.invert_yaxis()
    ax.set(xlim=(0.8, 1.0), xlabel="score", title="Per type")
    ax.grid(axis="x", alpha=0.3)
    ax.legend(loc="lower left", fontsize=8, frameon=False)

    ax = fig.add_subplot(gs[2])   # confidence: accuracy and fraction kept vs threshold
    ts = np.linspace(0, 0.95, 96)
    correct = (y == p).to_numpy()
    kept = np.array([(prob >= t).mean() for t in ts])
    acc_k = np.array([correct[prob >= t].mean() for t in ts])
    ax.plot(ts, acc_k, color="C0", label="accuracy of kept")
    ax.plot(ts, kept, color="C1", label="fraction kept")
    ax.set(xlabel="min. top-1 probability", ylim=(0.75, 1.005), title="Confidence threshold")
    ax.grid(alpha=0.3)
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    allp = d["celltype_pred_prob"].to_numpy()
    ax.text(0.02, 0.8, f"all {len(d):,} cells:\nmedian top-1 prob. {np.median(allp):.2f}\n"
            f"{(allp < 0.6).mean():.1%} below 0.6", fontsize=8, transform=ax.transData)

    for a in fig.axes:
        for s in ["top", "right"]:
            a.spines[s].set_visible(False)
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=130, bbox_inches="tight")
    print(OUT, f"n={len(o)} acc={acc:.4f}")
    print(pd.DataFrame({"precision": prec, "recall": rec, "F1": f1}).round(3).to_string())


if __name__ == "__main__":
    main()
