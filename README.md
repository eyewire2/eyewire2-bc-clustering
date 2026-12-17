# eyewire2-bc-clustering

How the bipolar cell (BC) type labels of Eyewire II came about, for the resource paper.

About 47,000 BC candidates were selected by their ribbon synapse count. Experts labelled about 5,000 of them. These labels were then scaled up to all clean candidates by clustering, and an expert refined the result. Since then, a classifier trained on those labels has predicted a type for every BC. This repo archives that process: the code as it was run, the labels after each step, and figures.

![Fig. 1](docs/fig1_label_flow.png)

**Fig. 1.** From BC candidates to type labels. Each column is a step, and each band is a group of cells. A band has the colour of the label it comes from; grey bands carry cells without a label. Red: candidates discarded before clustering.

## Steps

1. **Candidates** (machine): segments with more than 35 ribbons. 5,400 of the 46,981 are discarded as fragments, incomplete or in need of proofreading. That leaves 41,581 BCs.
2. **Human input** (human): 5,114 of them carry an expert label (16 types).
3. **Clustering** (machine): stratification profile and a few morphological features, Leiden clustering, then clusters split and merged by how well they tile the retina (mosaics). The result is 16 clusters; 14 are named by their majority expert label.
4. **Human refinement** (human): an expert checks the clusters against their mosaics. The two unnamed clusters become t9 or are split up, single cells are corrected, and unclear cells are marked uncertain or left blank.
5. **Today** (human + machine): the labels went into the cell sheet, where they have been curated since. A classifier trained on them predicts a type for every BC (Fig. 3).

The methods are described in the resource paper (Methods: "Features", "Classification", "Bipolar cell typing").

## Final types

![Fig. 2](docs/fig2_tsne.png)

**Fig. 2.** t-SNE of the BC feature space, coloured by the final types of the resource paper.

![Fig. 3](docs/fig3_classifier.png)

**Fig. 3.** How well the classifier recovers the labels on cells it was not trained on (96% accuracy). Left: confusions between labels and predictions. Middle: precision, recall and F1 per type. Right: accuracy when only confident predictions are kept. Most errors are between neighbouring types, such as t3a and t3b.

## Contents

| Folder | What |
| --- | --- |
| `log/` | Labels after each step, one file per step |
| `docs/` | The figures |
| `notebooks/` | Candidate selection, the clustering notebook as run, and later sheet updates |
| `src/` | Frozen copies of the code the notebooks used |
| `scripts/` | Figures, data export, and a replication of the clustering |

The notebooks are records and need the original database. The scripts run with `uv sync` and `uv run python scripts/<name>.py`.
