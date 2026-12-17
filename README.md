# eyewire2-bc-clustering

Archive of how the **initial bipolar cell (BC) type labels** of Eyewire II were obtained (resource paper, early 2026).
Starting from a small set of expert labels, the labels were scaled up to all ~42k BC candidates by unsupervised clustering, and then refined by an expert.
This repo is not a runnable package. It holds the code snapshots, the label logs of each step, figures, and a replication of the clustering from the exported table. The methods text is in eyewire2-resource-paper (`article.tex`, Methods sections "Features", "Classification" and "Bipolar cell typing").

The current BC labels are maintained elsewhere: later proofreading, new expert labels and the random forest classifier (eyewire2-datajoint, eyewire2-morphological-clustering).

![Fig. 1](docs/fig1_label_flow.png)

**Fig. 1.** BC candidates of the clustering run (46,981), and the flow of type labels for the 41,581 that were clustered. Red: candidates discarded before clustering (counts only, see step 0). The last column is the classifier's prediction for the same cells (sheet column "Cell Type (machine)", step 5). Columns are steps, black bars are labels, and bands are cells. The human-input labels are older (2026-01-21) than the candidate table (2026-02-05) but were read in the same run. A band has the colour of the label it comes from; grey bands carry cells that had no label yet. Made with `scripts/plot_label_flow.py` from `log/`.

## How the labels came about

| Step | Date | Who | Result | Log |
|---|---|---|---|---|
| 0a. Candidates | before 2026-02-05 | machine | Segments with > 35 ribbons, listed in the BC sheet. The clustering run read 46,981 of them with skeleton stats (`spsh_id=2` x `MorphoPyStatsBCs`). A recount on 2026-02-18 (`notebooks/candidate_selection/extract_BCs_from_ribbons-new.ipynb`) found 47,307, the number in the paper | none |
| 0b. Discarded | 2026-02-05 | machine | 5,400 discarded before clustering: 156 fragments, 5,024 failed the quality filters (height, hull size and shape, skeleton length; likely incomplete or needing proofreading), and 220 hull-perimeter outliers within their first-round Leiden cluster. That leaves 41,581 to cluster. How many of the discarded had a human label is not recorded | Notebook outputs only (cells 9, 31, 98). The discarded cells were not exported |
| 1. Human input | 2026-01-21 | human | Of the 41,581 clustered cells, 5,114 labelled by experts (16 types, incl. 10 NBCs) | `log/BC_types_human_2026-01-21.csv` |
| 2. Clustering | 2026-02-06 | machine | 16 clusters. 14 were named by their majority human label, 2 had no clear majority (`4`: 445 cells, `11`: 229). The clusters agree with 88% of the human input labels | `log/BC_types_machine_2026-02-06.csv` (`final_cluster`) |
| 3. Human refinement | 2026-02-25 | human | Clusters checked against mosaics. 38,163 machine labels kept. Cluster `4` became mostly t9 (333 of 445), cluster `11` was split into t2 (141) and RBC (76), 91 t8 -> t9 and 48 other per-cell corrections. 903 marked uncertain (`X OR Y`), 1,798 left blank (1,669 of them RBCs) | `log/BC_types_human_refined_2026-02-25.csv` |
| 4. Sheet today | 2026-12-15 | both | Step 3 was copied into the sheet on 2026-02-26. Since then: `X OR Y` resolved by script (2026-08-11, reliability set to low), more proofreading and expert labels, and classifier re-predictions. 99.9% of the step-3 labels are unchanged | `log/BC_types_sheet_2026-12-15.csv` (`celltype`) |
| 5. Classifier | 2026-12-15 | machine | Random forest on the BC-only feature space, trained on the sheet labels, predicts a type for every cell (Fig. 3). Agrees with 96.2% of the labelled cells (out-of-fold for these), and the 1,762 unlabelled cells are mostly predicted RBC (1,665). Its class prediction ("Cell Class (machine)") calls 54 of these cells non-BC (27 AC, 18 glia, 3 HC, 6 blank), too few for their own node in Fig. 1 | `log/BC_types_sheet_2026-12-15.csv` (`celltype_machine`, `cellclass_machine`), `log/BC_classifier_2026-12-15-11h.csv` |

From step 1 on, all numbers are of the 41,581 clustered cells. The four `BC_types_*` logs list the same cells (`cell` = SegID at the time of the clustering), in the same order.

- Steps 1 and 2 are the original logs (from the former `bc-typing` repo). They match the HF clustering table exactly (see below).
- Steps 3 and 4 were exported on 2026-12-17 from the sheet history in `eyewire2_track_labels` (branch `labels`). Step 3 is the sheet's refinement column of the 2026-02-25 snapshot. Step 4 is `Cell Type` in the BC sheet of 2026-12-15, matched to the cells via the sheet `Index` (`sheet_index`). 51 cells are no longer in that sheet (merged or removed).
- The cell-by-cell steps 1 and 3 can't be reproduced from code.
- `log/BC_classifier_2026-12-15-11h.csv` is the classifier run behind the 2026-12-15 sheet (all 46,177 cells it scored, not only the clustered ones): label, whether it was predicted out-of-fold, fold, prediction and top-1 probability. It was trimmed from `V:\data\Eyewire2\database-exports\clf_bcs\df_bcs_2026-12-15-11h.pickle`; the full report of that run is `classifier_report_2026-12-15.pdf` in the same folder. Its `cell` is the SegID of that run, so only 34,694 of the 41,581 clustered cells match it directly (SegIDs changed since); go via `sheet_index` for the rest. For labelled cells the sheet's "Cell Type (machine)" is this out-of-fold prediction (same 96.2% agreement and confusions).
- Discarded candidates were left out of the BC sheet until 2026-03-04, when 4,840 rows were added to it (snapshot "resource-paper"). Today's sheet has 5,032 rows that were not clustered, 4,339 of them with "Include in Resource Paper" = no. These are most likely the discarded candidates under newer SegIDs, but the two sets can't be matched cell by cell from here.

## Final types

![Fig. 2](docs/fig2_tsne.png)

**Fig. 2.** t-SNE of the BC-only feature space, coloured by the final BC types of the resource paper. Copied from eyewire2-figures (`figures/BC/v2026-09-16-15h/bc-tsne.png`, made by `notebooks/plot_BCs.ipynb` from HF data version 2026-09-16-15h, figures @ `6333719`).

![Fig. 3](docs/fig3_classifier.png)

**Fig. 3.** Out-of-fold performance of the type classifier of step 5. Left: confusion matrix (colour = fraction of the label row, numbers = cells). Middle: precision, recall and F1 per type, with the number of labelled cells. Right: accuracy and fraction of cells kept when only predictions above a top-1 probability are kept. Made with `scripts/plot_classifier_report.py` from `log/BC_classifier_2026-12-15-11h.csv`. The main confusions are between neighbouring types: t3a/t3b, t5o/t5i/t5t, t1/t2, t8/t9 and RBC/t6.

## Clustering: method step -> code

The methods text is in eyewire2-resource-paper (`article.tex`, section "Bipolar cell typing"). The notebook is `notebooks/clustering/BC_clustering_resource_paper.ipynb` (cell numbers below).

| Step | Where |
|---|---|
| Candidates: ribbon count > 35 | `notebooks/candidate_selection/extract_BCs_from_ribbons-new.ipynb` (output `..._BC_candidates_from_ribbon_counts_thres35.pickle`); ribbons: `src/datajoint_tables/ribbon_counts.py` |
| Quality filters (height > 10 um, hull perimeter < 300, diameter < 80, p/(d pi) ratio) | cells 27-30 (`ood_shape`, `include_in_clustering`); hull: `src/datajoint_tables/convex_hull.py` |
| Features: z-profile (`z_dens`, 50 B-spline basis, FPCA 12 PCs, density-weighted) + log hull/ribbons/tips/radius stats | cells 23-65; `src/utils/fda.py`, `src/utils/features.py`, `src/datajoint_tables/density_z.py`, `morphopy_stats*.py` |
| Leiden (k=5, res=2), outlier removal (robust z of hull perimeter, \|rel\|>2.5 or \|abs\|>30) | cells 86-102 |
| Coarse (k=20, res=1) + fine (k=10, res=5) Leiden | cells 103-107 |
| Coverage-based split of coarse clusters (mean count in occupied area > 1.5 -> fine labels) | cells 108-116; `src/utils/mosaics.py` (uses `cell_mosaics`) |
| Iterative merging (hull diameter rtol 0.3, depth 5th percentile atol 4, coverage score) | cells 117-127; `src/utils/dendrogram.py`, `src/utils/clustering.py` (`merge_clusters_by_coverage`) |
| Naming by majority label | cell 129 (`name_clusters_by_majority_label`) |
| Random forest type classifier | cells 75-85; `src/utils/classifier.py` |

Caveats:
- The "clip skeletons above z=25" step is not in the notebook. It is presumably inside the DataJoint `DensityZ` / `PercentilesZ` tables (`z_dens_id=3`, see `density_z.py`).
- `eyewire2-datajoint/eyewire2_datajoint/scripts/3_celltype_classifier/bc_classifier_config.yaml` is the later classifier config and is not copied here.

## Layout

| Path | Contents |
|---|---|
| `log/` | Labels per step (table above) |
| `docs/` | Figs. 1-3 |
| `notebooks/clustering/` | `BC_clustering_resource_paper.ipynb`: the clustering notebook as run (formerly "(DO NOT RUN) ..."; earlier copies, `BC_clustering_v1_FDA-embeddings` and bc-typing's `BC_types_machine_2026-02-06`, were byte-identical) |
| `notebooks/candidate_selection/` | Ribbon-count (> 35) BC candidate extraction |
| `notebooks/spreadsheet_updates/` | Later ribbon counts and links written into the BC sheet (pre-submission, first submission, revision); see its README |
| `src/utils/` | Frozen copy of `eyewire2_morphological_clustering.utils` |
| `src/datajoint_tables/` | Frozen copies of the eyewire2-datajoint feature tables used |
| `scripts/` | `export_parquet.py` (run's pickle -> HF parquet), `replicate_clustering.py` (re-runs the clustering from the parquet), `plot_label_flow.py` (Fig. 1), `plot_classifier_report.py` (Fig. 3), `data_io.py` (parquet array helpers) |

The notebooks need the DataJoint DB and the original package layout. Don't re-run them. The scripts run with `uv run python scripts/<name>.py`.

## Code provenance

- **eyewire2-morphological-clustering** @ `51c924b` (2026-03-27, "save BC resource paper version"): `src/utils/` and the notebooks. Notebook lineage: `FDA-embeddings_BCs_marg_resid` (2026-02-04) -> `BC_clustering_v1` -> `(DO NOT RUN) BC_clustering_resource_paper` (2026-03-11 copy, frozen 2026-03-27). Pinned deps back then: `datajoint>=0.14.6`, `morphopy>=0.7.3`, `skeliner==0.2.6`.
- **eyewire2-datajoint**: no tags or version bumps back then (`0.1.0` throughout), so versions are commits.
  - **`b088c55` (2026-02-03, "update bounds")** is the best estimate for the clustering run. The latest dates in the notebook's data and outputs are 2026-02-05/06 (classifier `MP-2026-02-05`, label sheet 2026-01-23), and the relevant tables were last touched on or before this commit. `src/datajoint_tables/{convex_hull,density_z,morphopy_stats*,utils_morphopy,utils_coverage}` are from it.
  - `d1535fd` (2026-03-26) was the HEAD when the notebook was frozen. `ribbon_counts.py` is from it: the table was added on 2026-03-05, after the run.
  - Database `ageuler_eyewire_ii_morph_bcs` (`aug=False`), z-density `z_dens_id=3`, spreadsheet `spsh_id=2`.
- **Uncertain**: the ribbon-threshold candidate pickle is dated 2026-02-19, after the 2026-02-05/06 outputs, so the notebook may have been re-run or edited after `b088c55`. Treat `b088c55`..`d1535fd` as the possible range. The relevant tables are the same in both, apart from small edits in `morphopy_stats*`.

## Data and replication

The notebook's last cell saved `df_train2` (the clustered cells after outlier removal) as `df_bc_2026-02-06-11h.pickle` (+ `df_bc_feat_names_...csv`), kept at `V:\data\Eyewire2\database-exports\bc_clustering\`. It matches the notebook's printed outputs.

- `scripts/export_parquet.py` trims it to the 80 columns the clustering used or produced. It writes `eyewire2-data/data-em/dataframes/df_bc_clustering_2026-02-06-11h.parquet` (HF dataset, `cell` int64 index; the round trip is exact). `data_config.yaml` points at it and expects `huggingface/eyewire2-data` next to this repo. Its `celltype_merged` and cluster columns are identical to `log/` steps 1 and 2.
- `scripts/replicate_clustering.py` re-runs notebook cells 103-129 with the frozen `src/utils`. Its dependencies are pinned to the morphological-clustering lock of the run (scanpy 1.11.5, leidenalg 0.11.0, igraph 1.0.0, cell-mosaics 0.1.0, ...).
  - **A. From the stored coarse/fine Leiden labels** (coverage split, dendrogram, coverage-based merging, majority naming): replicated **exactly**. Only coarse cluster 4 passes the split criterion, the merge log matches the notebook, and every cell gets the same labels.
  - **B. From the normalised features** (Leiden re-run): the Leiden partitions differ (coarse ARI 0.79, fine ARI 0.58; 17 instead of 19 coarse clusters, so a different coarse cluster is split). Leiden is deterministic here, so the cause is the kNN graph or the platform (the original ran on the Linux server). The final types are still stable: ARI 0.99 to the stored `final_cluster`, with the same 16 clusters. The largest moves are t3b <-> t3a/t4 (86 + 72 cells), 30 cells from unnamed `4` to t8, and 19 from t1 to t2. Unnamed clusters keep their numeric code, so stored `11` comes out as `8`.
- Can't be replicated from the export: FPCA and normalisation (fit on all 41,801 cells including the 220 outliers), the first Leiden round and outlier removal (outliers are not exported), the random forest classifier, and t-SNE (visualisation only; the stored coordinates are in the table).
