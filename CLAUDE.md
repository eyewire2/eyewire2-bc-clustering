# eyewire2-bc-clustering

Archive of the code behind the **initial** BC typing (resource paper, early 2026). It is a reference collection, not a runnable package. Read `README.md` (methods text + provenance) and `NOTES.md` (method step -> notebook cell / module map) first.

## Layout
- `notebooks/clustering/`: the original `BC_clustering_resource_paper.ipynb` (formerly "(DO NOT RUN) ...") and its predecessor `BC_clustering_v1_FDA-embeddings.ipynb`.
- `notebooks/candidate_selection/`: ribbon-count (>35) BC candidate extraction.
- `src/utils/`: frozen copy of `eyewire2_morphological_clustering.utils` @ `51c924b`.
- `src/datajoint_tables/`: frozen copies of the eyewire2-datajoint feature tables used (see README for commits).
- `main.py`, `pyproject.toml`: empty uv scaffold.

## Rules
- **Do not run or re-execute the notebooks.** They need the DataJoint DB, private paths and the original package layout. Never modify their outputs.
- Files here are historical snapshots: don't "fix", refactor or update them to the current methods. The latest BC typing lives in eyewire2-morphological-clustering (`notebooks/BC_classification/BC_clustering.ipynb`) and eyewire2-datajoint.
- To reconstruct a version of something, use git history of the source repos (commits in README) rather than editing files here.
- Add new provenance info to README.md (keep the pasted methods text at the top as is).
- Data is out of scope; methods are what matters.
- Workspace rules from the parent `eyewire2/CLAUDE.md` apply (repos stay independent; no new inter-repo dependencies). Y: and X: drives are read-only.
