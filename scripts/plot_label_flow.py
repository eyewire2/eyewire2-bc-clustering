"""Fig. 1: BC candidates, and the flow of BC type labels from the human input through the clustering
and the human refinement to the current sheet and its classifier predictions ("Cell Type (machine)"),
drawn from the CSVs in log/.

The first column is all candidates of the clustering run. Only the clustered cells were exported, so
the discarded ones are counts from the notebook outputs (DISCARDED) and end there.

    uv run python scripts/plot_label_flow.py   # -> docs/fig1_label_flow.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "log"
OUT = ROOT / "docs" / "fig1_label_flow.png"

STAGES = [  # (file, label column, column title); None = the candidates column
    (None, None, "BC candidates\n2026-02-05"),
    ("BC_types_human_2026-01-21.csv", "celltype", "Human input\n2026-01-21"),
    ("BC_types_machine_2026-02-06.csv", "final_cluster", "Clustering (machine)\n2026-02-06"),
    ("BC_types_human_refined_2026-02-25.csv", "celltype", "Human refinement\n2026-02-25"),
    ("BC_types_sheet_2026-12-15.csv", "celltype", "Sheet today\n2026-12-15"),
    ("BC_types_sheet_2026-12-15.csv", "celltype_machine", "Classifier (machine)\n2026-12-15"),
]
UNNAMED = {"4": "unnamed cluster 4", "11": "unnamed cluster 11"}   # clusters without a type name
CLUSTERED = "clustered"
# Candidates discarded before clustering, from the outputs of
# notebooks/clustering/BC_clustering_resource_paper.ipynb (46,981 sheet rows with skeleton stats):
DISCARDED = {
    "fragments": 156,             # cell 9: "Filtered out 156 fragments"
    "failed quality filters": 5024,   # cell 31: height, hull size/shape, skeleton length
    "hull-perimeter outliers": 220,   # cell 98: robust z within first-round Leiden clusters
}
RED = "#c0504d"
TAIL = ["unnamed cluster 4", "unnamed cluster 11", "uncertain (X OR Y)", "unlabelled", "not in sheet"]
GREY = "#cfcfcf"


def load() -> pd.DataFrame:
    cols = {}
    for i, (f, col, _) in enumerate(STAGES):
        if f is None:
            continue
        d = pd.read_csv(LOG / f, dtype=str, keep_default_na=False).set_index("cell")
        s = d[col].map(lambda x: UNNAMED.get(x, x))
        if "sheet" in f:
            s = s.where(d["sheet_index"].ne(""), "not in sheet")
        s = s.replace("", "unlabelled")
        s = s.where(~s.str.contains(" OR |,", regex=True), "uncertain (X OR Y)")
        cols[i] = s
    df = pd.DataFrame(cols)
    df.insert(0, 0, CLUSTERED)
    return df


def band(ax, x0, x1, y0a, y0b, y1a, y1b, color, alpha):
    """Filled band from [y0a, y0b] at x0 to [y1a, y1b] at x1 with S-shaped edges."""
    xm = (x0 + x1) / 2
    verts = [(x0, y0a), (xm, y0a), (xm, y1a), (x1, y1a), (x1, y1b), (xm, y1b), (xm, y0b), (x0, y0b), (x0, y0a)]
    codes = [MPath.MOVETO] + [MPath.CURVE4] * 3 + [MPath.LINETO] + [MPath.CURVE4] * 3 + [MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(verts, codes), fc=color, ec="none", alpha=alpha, lw=0))


def main():
    df = load()
    n = len(df) + sum(DISCARDED.values())
    types = [t for t in df[2].value_counts().index if t not in TAIL]
    types += sorted(set(df.stack()) - set(types) - set(TAIL) - {CLUSTERED})
    order = [CLUSTERED] + types + TAIL + list(DISCARDED)
    tab20 = plt.get_cmap("tab20").colors
    palette = [tab20[k] for k in list(range(1, 14, 2)) + list(range(17, 20, 2)) + list(range(0, 14, 2)) + [16, 18]]
    color = {t: palette[i % len(palette)] for i, t in enumerate(types)}
    color.update({t: GREY for t in TAIL + [CLUSTERED]})

    def counts_of(i):
        c = df[i].value_counts()
        return pd.concat([c, pd.Series(DISCARDED)]) if i == 0 else c

    gap = 0.004 * n
    width, xs = 0.035, np.arange(len(STAGES)) * 1.0
    pos = {}   # (stage, label) -> bottom y
    for i in range(len(STAGES)):
        counts = counts_of(i)
        y = 0.0
        for t in order:
            if t in counts:
                pos[(i, t)] = y
                y += counts[t] + gap

    height = max(pos[k] for k in pos) + gap
    fig, ax = plt.subplots(figsize=(19, 9.5))
    for i in range(len(STAGES) - 1):
        ct = pd.crosstab(df[i], df[i + 1])
        out_y = {t: pos[(i, t)] for t in ct.index}
        in_y = {t: pos[(i + 1, t)] for t in ct.columns}
        for s in order:          # outgoing flows ordered by target, incoming by source
            if s not in ct.index:
                continue
            for t in order:
                if t not in ct.columns or ct.loc[s, t] == 0:
                    continue
                v = ct.loc[s, t]
                c, alpha = color[s], (0.55 if s == t else 0.85)   # coloured by source: grey = no label yet
                if s in TAIL or s == CLUSTERED:
                    alpha = 0.5
                band(ax, xs[i] + width / 2, xs[i + 1] - width / 2,
                     height - out_y[s], height - out_y[s] - v, height - in_y[t], height - in_y[t] - v, c, alpha)
                out_y[s] += v
                in_y[t] += v

    for i, (_, _, title) in enumerate(STAGES):
        counts = counts_of(i)
        ax.text(xs[i], height + 0.02 * n, title, ha="center", va="bottom", fontsize=11, fontweight="bold")
        for t in order:
            if t not in counts:
                continue
            y0, v = height - pos[(i, t)] - counts[t], counts[t]
            ax.add_patch(Rectangle((xs[i] - width / 2, y0), width, v, fc=RED if t in DISCARDED else "#222222", ec="none"))
            if t in DISCARDED:
                continue
            if v >= 0.005 * n and not (i == 1 and t not in TAIL):
                ha, dx = ("left", width / 2 + 0.01) if i < len(STAGES) - 1 else ("right", -width / 2 - 0.01)
                ax.text(xs[i] + dx, y0 + v / 2, f"{t} {v:,}", ha=ha, va="center", fontsize=8.5)

    lab = df[1][~df[1].isin(TAIL)]   # human input: one label for all labelled cells (nodes too small)
    ax.text(xs[1] + width / 2 + 0.01, height - (pos[(1, lab.value_counts().index[-1])] + lab.value_counts().iloc[-1]) / 2,
            f"labelled {len(lab):,}\n({lab.nunique()} types)", ha="left", va="center", fontsize=8.5)
    y_top = height - pos[(0, list(DISCARDED)[0])]   # discarded candidates: one bracket label
    y_bot = height - pos[(0, list(DISCARDED)[-1])] - DISCARDED[list(DISCARDED)[-1]]
    ax.text(xs[0] + width / 2 + 0.01, (y_top + y_bot) / 2,
            f"discarded {sum(DISCARDED.values()):,}\n" + "\n".join(f"  {k} {v:,}" for k, v in DISCARDED.items()),
            ha="left", va="center", fontsize=8.5, color=RED)
    ax.set(xlim=(xs[0] - 0.05, xs[-1] + 0.05), ylim=(-0.01 * n, height + 0.08 * n))
    ax.axis("off")
    fig.tight_layout()
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=130)
    print(f"{OUT}  ({n:,} cells)")
    for i, (_, _, title) in enumerate(STAGES):
        print(title.replace("\n", " "), counts_of(i).to_dict())


if __name__ == "__main__":
    main()
