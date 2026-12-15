## Code provenance (added by Claude Code, 2026-12-14)

This repo is a snapshot of the code used for the initial BC typing. See [NOTES.md](NOTES.md) for the step -> code map.

- **eyewire2-morphological-clustering** @ `51c924b` (2026-03-27, "save BC resource paper version"): `src/utils/`, notebooks. Notebook lineage: `FDA-embeddings_BCs_marg_resid` (2026-02-04) -> `BC_clustering_v1` -> `(DO NOT RUN) BC_clustering_resource_paper` (2026-03-11 copy).
- **eyewire2-datajoint**: no tags or version bumps back then (`pyproject` was `0.1.0` throughout), so versions are commits:
  - **`b088c55` (2026-02-03, "update bounds")** is the best estimate for the clustering run. The latest dates in the notebook's data and outputs are 2026-02-05/06 (classifier `MP-2026-02-05`, label sheet 2026-01-23), and the relevant tables (z-density with `zlim`, MorphoPy stats, convex hull) were last touched on or before this commit. `src/datajoint_tables/{convex_hull,density_z,morphopy_stats*,utils_morphopy,utils_coverage}` are from it.
  - `d1535fd` (2026-03-26) is the datajoint HEAD when the notebook was frozen; `ribbon_counts.py` is from it (the table was added 2026-03-05, after the run, so it is not what the clustering used).
  - Database: `ageuler_eyewire_ii_morph_bcs` (`aug=False`), z-density `z_dens_id=3`, spreadsheet `spsh_id=2`.
- Pinned deps in morphological-clustering at that time: `datajoint>=0.14.6`, `morphopy>=0.7.3`, `skeliner==0.2.6`.
- **Uncertain**: the ribbon-threshold candidate pickle is dated 2026-02-19, i.e. after the 02-05/06 outputs, so the notebook may have been re-run or edited later than `b088c55`. Treat `b088c55`..`d1535fd` as the possible range; the relevant tables are unchanged between them except small edits in `morphopy_stats*`.

## Data and replication (added by Claude Code, 2026-12-15)

The notebook's last cell saved `df_train2` (the clustered cells after outlier removal) as `df_bc_2026-02-06-11h.pickle` (+ `df_bc_feat_names_...csv`), kept at `V:\data\Eyewire2\database-exports\bc_clustering\`. It matches the notebook's printed outputs (16 final clusters, unnamed clusters `4` with 445 cells / 55 labelled / 0.58 t9 and `11` with 229 cells / 0 labelled, `field_bounds`, Leiden sub-labels per final cluster).

- `scripts/export_parquet.py` trims it to the 80 columns the clustering used or produced and writes `eyewire2-data/data-em/dataframes/df_bc_clustering_2026-02-06-11h.parquet` (HF dataset; arrays serialised as in eyewire2-datajoint's `prepare_manuscript_df.py`; `cell` int64 index). Exact round trip checked.
- `data_config.yaml` points at it (expects the shared `huggingface/eyewire2-data` folder next to this repo, as in eyewire2-figures).
- `scripts/replicate_clustering.py` (`uv sync`, then `uv run python scripts/replicate_clustering.py`) re-runs notebook cells 103-129 with the frozen `src/utils` and dependencies pinned to the morphological-clustering lock of the run (scanpy 1.11.5, leidenalg 0.11.0, igraph 1.0.0, cell-mosaics 0.1.0, ...):
  - **A. From the stored coarse/fine Leiden labels** (coverage split, dendrogram, coverage-based merging, majority naming): replicated **exactly**. Only coarse cluster 4 passes the split criterion, the merge log is identical to the notebook's, and `leiden_cluster`, `merged_cluster_str`, `merged_cluster` and `final_cluster` match for every cell.
  - **B. From the normalised features** (Leiden re-run): the Leiden partitions themselves differ (coarse ARI 0.79, fine ARI 0.58; 17 instead of 19 coarse clusters, so a different coarse cluster gets split). Run to run Leiden here is deterministic, so the difference comes from the kNN graph / platform (the original ran on the Linux server). The final types are nevertheless stable: ARI 0.99 to the stored `final_cluster`, the same 16 clusters (14 named types + 2 unnamed; unnamed clusters keep their code, so stored `11` comes out as `8`), and the largest moves are t3b<->t3a/t4 (86 + 72 cells), 30 cells of unnamed `4` -> t8 and t1 -> t2 (19).
- Not replicable from the export: FPCA and normalisation (fit on all 41,801 cells incl. the 220 outliers), the first Leiden round + outlier removal (outliers not exported), the random forest classifier, and t-SNE (visualisation only; the stored coordinates are in the table).
