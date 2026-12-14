## Code provenance (added by Claude Code, 2026-12-14)

This repo is a snapshot of the code used for the initial BC typing. See [NOTES.md](NOTES.md) for the step -> code map.

- **eyewire2-morphological-clustering** @ `51c924b` (2026-03-27, "save BC resource paper version"): `src/utils/`, notebooks. Notebook lineage: `FDA-embeddings_BCs_marg_resid` (2026-02-04) -> `BC_clustering_v1` -> `(DO NOT RUN) BC_clustering_resource_paper` (2026-03-11 copy).
- **eyewire2-datajoint**: no tags or version bumps back then (`pyproject` was `0.1.0` throughout), so versions are commits:
  - **`b088c55` (2026-02-03, "update bounds")** is the best estimate for the clustering run. The latest dates in the notebook's data and outputs are 2026-02-05/06 (classifier `MP-2026-02-05`, label sheet 2026-01-23), and the relevant tables (z-density with `zlim`, MorphoPy stats, convex hull) were last touched on or before this commit. `src/datajoint_tables/{convex_hull,density_z,morphopy_stats*,utils_morphopy,utils_coverage}` are from it.
  - `d1535fd` (2026-03-26) is the datajoint HEAD when the notebook was frozen; `ribbon_counts.py` is from it (the table was added 2026-03-05, after the run, so it is not what the clustering used).
  - Database: `ageuler_eyewire_ii_morph_bcs` (`aug=False`), z-density `z_dens_id=3`, spreadsheet `spsh_id=2`.
- Pinned deps in morphological-clustering at that time: `datajoint>=0.14.6`, `morphopy>=0.7.3`, `skeliner==0.2.6`.
- **Uncertain**: the ribbon-threshold candidate pickle is dated 2026-02-19, i.e. after the 02-05/06 outputs, so the notebook may have been re-run or edited later than `b088c55`. Treat `b088c55`..`d1535fd` as the possible range; the relevant tables are unchanged between them except small edits in `morphopy_stats*`.
