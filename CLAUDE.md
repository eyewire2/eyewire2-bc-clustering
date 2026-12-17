# eyewire2-bc-clustering

Archive of how the **initial** BC type labels were obtained (resource paper, early 2026): human labels -> clustering -> human refinement -> sheet. It is a reference collection, not a runnable package. Read `README.md` first (steps, Fig. 1, method step -> code map, provenance, replication).

## Layout

- `log/`: labels per step from step 1 on (candidates discarded before clustering are counts only, `DISCARDED` in `plot_label_flow.py`), one row per clustered cell (SegID `cell`), same order in all files. Human input and machine come from the former `bc-typing` repo. Human refinement and sheet today were exported from `eyewire2_track_labels` (branch `labels`) on 2026-12-17.
- `log/BC_classifier_2026-12-15-11h.csv`: the classifier run behind the 2026-12-15 sheet (trimmed from `V:\data\Eyewire2\database-exports\clf_bcs\`).
- `docs/`: Fig. 1 (`scripts/plot_label_flow.py`), Fig. 2 (t-SNE copied from eyewire2-figures), Fig. 3 (`scripts/plot_classifier_report.py`).
- `notebooks/clustering/BC_clustering_resource_paper.ipynb`: the clustering notebook (only copy; earlier copies were identical). `notebooks/candidate_selection/`: ribbon-count candidates. `notebooks/spreadsheet_updates/`: later ribbon-count/link updates of the BC sheet (own README).
- `src/utils/`, `src/datajoint_tables/`: frozen copies (commits in README).
- `scripts/`: `export_parquet.py`, `replicate_clustering.py`, `plot_label_flow.py`, `plot_classifier_report.py`, `data_io.py`.
- Methods text: eyewire2-resource-paper `article.tex` (sections Features, Classification, Bipolar cell typing); not kept here.
- `data_config.yaml`: path to the HF parquet (`../huggingface/eyewire2-data/...`). `pyproject.toml`: deps pinned to the morphological-clustering lock of the run (Python 3.12, `uv run`).

## Rules

- **Do not run or re-execute the notebooks.** They need the DataJoint DB, private paths and the original package layout. Never modify their outputs.
- Files here are historical snapshots: don't "fix", refactor or update them to the current methods. The latest BC typing lives in eyewire2-morphological-clustering (`notebooks/BC_classification/BC_clustering.ipynb`) and eyewire2-datajoint.
- `log/` files are records: don't change the existing ones. A newer "sheet today" goes in a new dated file (with the matching classifier export); then update `STAGES` in `plot_label_flow.py`, `CSV` in `plot_classifier_report.py`, the figures and the README table.
- Fig. 1 and the docs name no people: steps are only "human" or "machine".
- To reconstruct a version of something, use git history of the source repos (commits in README) rather than editing files here. Add new provenance info to README.md.
- Data: the exported clustering table on HF (`data-em/dataframes/df_bc_clustering_2026-02-06-11h.parquet`, see `data_config.yaml`) and `log/`. The source pickle is `V:\data\Eyewire2\database-exports\bc_clustering\` (read only). New code goes in `scripts/` and loads the frozen `src/utils` unchanged (`replicate_clustering.load_utils`).
- Workspace rules from the parent `eyewire2/CLAUDE.md` apply (repos stay independent; no new inter-repo dependencies). Y: and X: drives are read-only.
