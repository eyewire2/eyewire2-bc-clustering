# eyewire2-bc-clustering

Archive of how the **initial** BC type labels were obtained (resource paper, early 2026): candidates -> human labels -> clustering -> human refinement -> sheet -> classifier. A reference collection, not a runnable package. `README.md` is a short overview for human readers; **all details, numbers, caveats and references live in this file**. Keep it that way: new provenance, caveats and numbers go here, not into the README.

## Rules

- **Do not run or re-execute the notebooks.** They need the DataJoint DB, private paths and the original package layout. Never modify their outputs.
- Files here are historical snapshots: don't "fix", refactor or update them to the current methods. The latest BC typing lives in eyewire2-morphological-clustering (`notebooks/BC_classification/BC_clustering.ipynb`) and eyewire2-datajoint.
- `log/` files are records: don't change the existing ones. A newer "sheet today" goes in a new dated file (with the matching classifier export); then update `STAGES` in `plot_label_flow.py`, `CSV` in `plot_classifier_report.py`, the figures and the step table below.
- Figures and docs name no people: steps are only "human" or "machine".
- To reconstruct a version of something, use git history of the source repos (commits below) rather than editing files here.
- Data: the exported clustering table on HF (`data-em/dataframes/df_bc_clustering_2026-02-06-11h.parquet`, see `data_config.yaml`) and `log/`. Source pickles are on `V:\data\Eyewire2\database-exports\` (read only). New code goes in `scripts/` and loads the frozen `src/utils` unchanged (`replicate_clustering.load_utils`).
- Workspace rules from the parent `eyewire2/CLAUDE.md` apply (repos stay independent; no new inter-repo dependencies). Y: and X: drives are read-only.

## Layout

| Path | Contents |
| --- | --- |
| `log/BC_types_*.csv` | Labels per step from step 1 on, one row per clustered cell (SegID `cell`), same 41,581 cells in the same order in all four files |
| `log/BC_classifier_2026-12-15-11h.csv` | Classifier run behind the 2026-12-15 sheet (see step 5) |
| `docs/` | Fig. 1 (`scripts/plot_label_flow.py`), Fig. 2 (t-SNE copied from eyewire2-figures), Fig. 3 (`scripts/plot_classifier_report.py`) |
| `notebooks/clustering/BC_clustering_resource_paper.ipynb` | The clustering notebook as run (formerly "(DO NOT RUN) ..."). Earlier copies, `BC_clustering_v1_FDA-embeddings` and bc-typing's `BC_types_machine_2026-02-06`, were byte-identical and were removed |
| `notebooks/candidate_selection/` | Ribbon-count (> 35) candidate extraction (`extract_BCs_from_ribbons-new.ipynb`, 2026-02-18/19) |
| `notebooks/spreadsheet_updates/` | Later ribbon counts and links written into the BC sheet (pre-submission, first submission, revision); own README |
| `src/utils/` | Frozen copy of `eyewire2_morphological_clustering.utils` @ `51c924b` |
| `src/datajoint_tables/` | Frozen copies of the eyewire2-datajoint feature tables used (commits below) |
| `scripts/` | `export_parquet.py` (run's pickle -> HF parquet), `replicate_clustering.py` (re-runs the clustering from the parquet), `plot_label_flow.py` (Fig. 1), `plot_classifier_report.py` (Fig. 3), `data_io.py` (parquet array helpers, copied from eyewire2-datajoint) |
| `data_config.yaml`, `pyproject.toml` | Path to the HF parquet (`../huggingface/eyewire2-data/...`); deps pinned to the morphological-clustering lock of the run (lock @ `208cd36`, Python 3.12, `uv run`) |

The methods text is in eyewire2-resource-paper `article.tex` (Methods: "Features", "Classification", "Bipolar cell typing", around lines 746-800); it is not kept here.

## Steps in detail

| Step | Date | Who | Result | Log |
| --- | --- | --- | --- | --- |
| 0a. Candidates | before 2026-02-05 | machine | Segments with > 35 ribbons, listed in the BC sheet. The clustering run read 46,981 of them with skeleton stats (`spsh_id=2` x `MorphoPyStatsBCs`). A recount on 2026-02-18 (`extract_BCs_from_ribbons-new.ipynb`) found 47,307, the number in the paper (`\nSegWithRibbons`) | none |
| 0b. Discarded | 2026-02-05 | machine | 5,400 discarded: 156 fragments (notebook cell 9), 5,024 failed the quality filters (cell 31: height, hull size and shape, skeleton length), 220 hull-perimeter outliers within their first-round Leiden cluster (cell 98). Leaves 41,581. How many of the discarded had a human label is not recorded | Counts only (`DISCARDED` in `plot_label_flow.py`); the discarded cells were never exported |
| 1. Human input | 2026-01-21 | human | 5,114 of the 41,581 labelled (16 types, incl. 10 NBCs). Older than the candidate table, but read in the same run | `BC_types_human_2026-01-21.csv` |
| 2. Clustering | 2026-02-06 | machine | 16 clusters, 14 named by majority label, 2 unnamed (`4`: 445 cells, `11`: 229). Agrees with 88% of the human input labels | `BC_types_machine_2026-02-06.csv` (`final_cluster`) |
| 3. Human refinement | 2026-02-25 | human | 38,163 machine labels kept. Cluster `4` -> mostly t9 (333 of 445), `11` -> t2 (141) and RBC (76), 91 t8 -> t9, 48 other per-cell corrections. 903 uncertain (`X OR Y`), 1,798 blank (1,669 of them RBCs) | `BC_types_human_refined_2026-02-25.csv` |
| 4. Sheet today | 2026-12-15 | both | Step 3 copied into the sheet on 2026-02-26. Since then: `X OR Y` resolved by script (2026-08-11, reliability set to low), more proofreading and expert labels, classifier re-predictions. 99.9% of step-3 labels unchanged; 1,762 unlabelled | `BC_types_sheet_2026-12-15.csv` (`celltype`) |
| 5. Classifier | 2026-12-15 | machine | Random forest on the BC-only feature space, trained on the sheet labels. Agrees with 96.2% of the labelled cells; the 1,762 unlabelled cells are mostly predicted RBC (1,665). Its cell-class prediction calls 54 cells non-BC (27 AC, 18 glia, 3 HC, 6 blank): too few for a node in Fig. 1 | `BC_types_sheet_2026-12-15.csv` (`celltype_machine`, `cellclass_machine`), `BC_classifier_2026-12-15-11h.csv` |

### Log provenance and caveats

- Steps 1 and 2: the original logs from the former `bc-typing` repo (GitHub `eyewire2/bc-typing`, local clone deleted 2026-12-17). They match the HF clustering table exactly (`celltype_merged` and cluster columns).
- Steps 3 and 4: exported on 2026-12-17 from the sheet history in `eyewire2_track_labels` (branch `labels`). Step 3 is the sheet column `bc_cell_type_berson` of the 2026-02-25 snapshot (identical to that repo's dashboard). Step 4 is `Cell Type` / `Cell Type (machine)` / `Cell Class (machine)` of the local BC sheet CSV of 2026-12-15, matched via the sheet `Index` (`sheet_index`). 51 cells are no longer in that sheet (merged or removed). `eyewire2_track_labels/track_labels/bc_rounds.py` reads `log/` from here.
- Steps 1 and 3 are cell-by-cell human work and can't be reproduced from code.
- `BC_classifier_2026-12-15-11h.csv`: trimmed from `V:\data\Eyewire2\database-exports\clf_bcs\df_bcs_2026-12-15-11h.pickle` (MultiIndex, `cell` = level 0); report `classifier_report_2026-12-15.pdf` in the same folder. All 46,177 scored cells: label, `celltype_oof` (predicted out-of-fold), fold, prediction, top-1 probability, class prediction. OOF accuracy 0.9616 on 39,685 = the PDF. Its `cell` is that run's SegID, so only 34,694 of the 41,581 clustered cells match directly; go via `sheet_index` for the rest. For labelled cells the sheet's `Cell Type (machine)` is the OOF prediction (same agreement and confusions).
- Discarded candidates were not in the BC sheet until 2026-03-04, when 4,840 rows were added (snapshot "resource-paper"). The 2026-12-15 sheet has 5,032 rows that were not clustered, 4,339 with "Include in Resource Paper" = no. Most likely the discarded candidates under newer SegIDs, but not matchable cell by cell. Per-cell reasons would need the old DataJoint tables (`ageuler_eyewire_ii_morph_bcs`, `spsh_id=2`).
- Fig. 2: `eyewire2-figures/figures/BC/v2026-09-16-15h/bc-tsne.png`, made by `notebooks/plot_BCs.ipynb` from HF data version 2026-09-16-15h (figures @ `6333719`), coloured by the paper's final labels.

## Clustering: method step -> code

Notebook `notebooks/clustering/BC_clustering_resource_paper.ipynb` (cell numbers below).

| Step | Where |
| --- | --- |
| Candidates: ribbon count > 35 | `notebooks/candidate_selection/extract_BCs_from_ribbons-new.ipynb` (output `..._BC_candidates_from_ribbon_counts_thres35.pickle`); ribbons: `src/datajoint_tables/ribbon_counts.py` |
| Fragments, quality filters (height > 10 um, hull perimeter < 300, diameter < 80, p/(d pi) ratio, skeleton length < 750) | cells 9, 27-31 (`ood_shape`, `include_in_clustering`); hull: `src/datajoint_tables/convex_hull.py` |
| Features: z-profile (`z_dens`, 50 B-spline basis, FPCA 12 PCs, density-weighted) + log hull/ribbons/tips/radius stats | cells 23-65; `src/utils/fda.py`, `src/utils/features.py`, `src/datajoint_tables/density_z.py`, `morphopy_stats*.py` |
| Leiden (k=5, res=2), outlier removal (robust z of hull perimeter, \|rel\|>2.5 and \|abs\|>30) | cells 86-102 |
| Coarse (k=20, res=1) + fine (k=10, res=5) Leiden | cells 103-107 |
| Coverage-based split of coarse clusters (mean count in occupied area > 1.5 -> fine labels) | cells 108-116; `src/utils/mosaics.py` (uses `cell_mosaics`) |
| Iterative merging (hull diameter rtol 0.3, depth 5th percentile atol 4, coverage score) | cells 117-127; `src/utils/dendrogram.py`, `src/utils/clustering.py` (`merge_clusters_by_coverage`) |
| Naming by majority label | cell 129 (`name_clusters_by_majority_label`) |
| Random forest type classifier (of that time) | cells 75-85; `src/utils/classifier.py` |

Caveats:

- The "clip skeletons above z=25" step is not in the notebook; presumably inside the DataJoint `DensityZ` / `PercentilesZ` tables (`z_dens_id=3`, see `density_z.py`).
- `eyewire2-datajoint/eyewire2_datajoint/scripts/3_celltype_classifier/bc_classifier_config.yaml` is the later classifier config and is not copied here.

## Code provenance

- **eyewire2-morphological-clustering** @ `51c924b` (2026-03-27, "save BC resource paper version"): `src/utils/` and the notebooks. Notebook lineage: `FDA-embeddings_BCs_marg_resid` (2026-02-04) -> `BC_clustering_v1` -> `(DO NOT RUN) BC_clustering_resource_paper` (2026-03-11 copy, frozen 2026-03-27). Pinned deps back then: `datajoint>=0.14.6`, `morphopy>=0.7.3`, `skeliner==0.2.6`.
- **eyewire2-datajoint**: no tags or version bumps back then (`0.1.0` throughout), so versions are commits.
  - **`b088c55` (2026-02-03, "update bounds")** is the best estimate for the clustering run. The latest dates in the notebook's data and outputs are 2026-02-05/06 (classifier `MP-2026-02-05`, label sheet 2026-01-23), and the relevant tables were last touched on or before this commit. `src/datajoint_tables/{convex_hull,density_z,morphopy_stats*,utils_morphopy,utils_coverage}` are from it.
  - `d1535fd` (2026-03-26) was HEAD when the notebook was frozen. `ribbon_counts.py` is from it (table added 2026-03-05, after the run).
  - Database `ageuler_eyewire_ii_morph_bcs` (`aug=False`), z-density `z_dens_id=3`, spreadsheet `spsh_id=2`.
- **Uncertain**: the ribbon-threshold candidate pickle is dated 2026-02-19, after the 2026-02-05/06 outputs, so the notebook may have been re-run or edited after `b088c55`. Treat `b088c55`..`d1535fd` as the possible range; the relevant tables are the same in both apart from small edits in `morphopy_stats*`.

## Data and replication

The notebook's last cell saved `df_train2` (clustered cells after outlier removal) as `df_bc_2026-02-06-11h.pickle` (+ `df_bc_feat_names_...csv`) in `V:\data\Eyewire2\database-exports\bc_clustering\`. It matches the notebook's printed outputs.

- `scripts/export_parquet.py` trims it to the 80 columns the clustering used or produced -> `eyewire2-data/data-em/dataframes/df_bc_clustering_2026-02-06-11h.parquet` (HF, uploaded aececbc; `cell` int64 index; arrays via `serialize_numpy_arrays`; exact round trip).
- `scripts/replicate_clustering.py` re-runs notebook cells 103-129 with the frozen `src/utils` and pinned deps (scanpy 1.11.5, leidenalg 0.11.0, igraph 1.0.0, cell-mosaics 0.1.0, ...).
  - **A. From the stored coarse/fine Leiden labels** (coverage split, dendrogram, coverage-based merging, majority naming): replicated **exactly**. Only coarse cluster 4 passes the split criterion, the merge log matches the notebook, every cell gets the same labels.
  - **B. From the normalised features** (Leiden re-run): partitions differ (coarse ARI 0.79, fine ARI 0.58; 17 instead of 19 coarse clusters, so a different coarse cluster is split). Leiden is deterministic here, so the cause is the kNN graph or platform (original ran on the Linux server). Final types still stable: ARI 0.99 to stored `final_cluster`, same 16 clusters. Largest moves: t3b <-> t3a/t4 (86 + 72 cells), 30 cells from unnamed `4` to t8, 19 from t1 to t2. Unnamed clusters keep their numeric code, so stored `11` comes out as `8`.
- Not replicable from the export: FPCA and normalisation (fit on all 41,801 cells incl. the 220 outliers), the first Leiden round and outlier removal (outliers not exported), the random forest classifier, and t-SNE (visualisation only; stored coordinates are in the table).
