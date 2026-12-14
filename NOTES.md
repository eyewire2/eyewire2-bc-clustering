# Where the initial BC typing lives

Snapshots, not runnable as-is (DataJoint DB + `eyewire2_morphological_clustering` imports). Source: eyewire2-morphological-clustering @ `51c924b` (2026-03-27, "save BC resource paper version"); DataJoint tables from eyewire2-datajoint @ `d1535fd` (2026-03-26).

Notebook lineage: `FDA-embeddings_BCs_marg_resid` (2026-02-04) -> `BC_clustering_v1` -> `(DO NOT RUN) BC_clustering_resource_paper` (2026-03-11 copy, frozen 03-27).

## README step -> code

| Step | Where |
|---|---|
| Candidates: ribbon count > 35 | `notebooks/candidate_selection/extract_BCs_from_ribbons*.ipynb` (output `..._BC_candidates_from_ribbon_counts_thres35.pickle`); ribbons: `src/datajoint_tables/ribbon_counts.py` |
| Quality filters (height > 10 um, hull perimeter < 300, diameter < 80, p/(d pi) ratio) | clustering notebook, cells 27-30 (`ood_shape`, `include_in_clustering`); hull: `src/datajoint_tables/convex_hull.py` |
| Features: z-profile (`z_dens`, 50 B-spline basis, FPCA 12 PCs, density-weighted) + log hull/ribbons/tips/radius stats | notebook cells 23-65; `src/utils/fda.py`, `src/utils/features.py`, `src/datajoint_tables/density_z.py`, `morphopy_stats*.py` |
| Leiden (k=5, res=2), outlier removal (robust z of hull perimeter, \|rel\|>2.5 or \|abs\|>30) | notebook cells 86-102 |
| Coarse (k=20, res=1) + fine (k=10, res=5) Leiden | cells 103-107 |
| Coverage-based split of coarse clusters (mean count in occupied area > 1.5 -> fine labels) | cells 108-116; `src/utils/mosaics.py` (uses `cell_mosaics`) |
| Iterative merging (hull diameter rtol 0.3, depth 5th percentile atol 4, coverage score) | cells 117-127; `src/utils/dendrogram.py`, `src/utils/clustering.py` (`merge_clusters_by_coverage`) |
| Naming by majority label | cell 129 (`name_clusters_by_majority_label`) |
| Random forest type classifier | cells 75-85; `src/utils/classifier.py` |

## Not found / caveats
- The "clip skeletons above z=25" step is not in the notebook; it is presumably inside the DataJoint `DensityZ` / `PercentilesZ` tables (z_dens_id=3). Check `density_z.py`.
- The final human refinement (t8/t9 split, mosaic violators) was manual; not reproducible from code.
- `eyewire2-datajoint/eyewire2_datajoint/scripts/3_celltype_classifier/bc_classifier_config.yaml` is the later classifier config, not copied.
