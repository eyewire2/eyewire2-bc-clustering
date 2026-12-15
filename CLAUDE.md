# eyewire2-bc-clustering

Archive of the code behind the **initial** BC typing (resource paper, early 2026). It is a reference collection, not a runnable package. Read `README.md` (methods text + provenance) and `NOTES.md` (method step -> notebook cell / module map) first.

## Layout
- `notebooks/clustering/`: the original `BC_clustering_resource_paper.ipynb` (formerly "(DO NOT RUN) ...") and its predecessor `BC_clustering_v1_FDA-embeddings.ipynb`.
- `notebooks/candidate_selection/`: ribbon-count (>35) BC candidate extraction.
- `src/utils/`: frozen copy of `eyewire2_morphological_clustering.utils` @ `51c924b`.
- `src/datajoint_tables/`: frozen copies of the eyewire2-datajoint feature tables used (see README for commits).
- `scripts/`: `export_parquet.py` (run's pickle -> trimmed HF parquet), `replicate_clustering.py` (re-runs the clustering from that parquet with the frozen utils), `data_io.py` (parquet array helpers, copied from eyewire2-datajoint).
- `data_config.yaml`: path to the HF parquet (`../huggingface/eyewire2-data/...`); `pyproject.toml`: deps pinned to the morphological-clustering lock of the run (Python 3.12, `uv run`).

## Rules
- **Do not run or re-execute the notebooks.** They need the DataJoint DB, private paths and the original package layout. Never modify their outputs.
- Files here are historical snapshots: don't "fix", refactor or update them to the current methods. The latest BC typing lives in eyewire2-morphological-clustering (`notebooks/BC_classification/BC_clustering.ipynb`) and eyewire2-datajoint.
- To reconstruct a version of something, use git history of the source repos (commits in README) rather than editing files here.
- Add new provenance info to README.md (keep the pasted methods text at the top as is).
- Data: only the exported clustering table on HF (`data-em/dataframes/df_bc_clustering_2026-02-06-11h.parquet`, see `data_config.yaml`); the source pickle is `V:\data\Eyewire2\database-exports\bc_clustering\` (read only). New code goes in `scripts/` and loads the frozen `src/utils` unchanged (`replicate_clustering.load_utils`).
- Workspace rules from the parent `eyewire2/CLAUDE.md` apply (repos stay independent; no new inter-repo dependencies). Y: and X: drives are read-only.
