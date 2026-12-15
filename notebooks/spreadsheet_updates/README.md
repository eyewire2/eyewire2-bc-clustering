# BC ribbon statistics ("All BCs" sheet)

Ribbon count, IPL count, mean ribbon size, `ribbon_status` and a Neuroglancer link per BC. The results are written
to `/gpfs01/berens/data/data/Eyewire2/ribbons/bc_df_ribbon_add/` as xlsx and copied **by hand** into the "All BCs"
tab.

## Versioning

Nothing manages versions here; it comes down to file names. Keep in mind:

- **Ribbon tables** are versioned by the date in the filename. A `cell_<unix ts>` column records which segmentation
  timestamp the segment IDs refer to.
- **The Google Sheet is not versioned.** Every notebook loads the *live* sheet
  (`SPREADSHEET_ID = 1o4i53h92oyzsBc8jEWKmF8ZnfyXKXtFCTaYSecs8tBk`, CSV export). Re-running a notebook will not
  reproduce an old xlsx. The xlsx files are the only snapshots of the sheet.
- The BC tab ID changed over time: `1878341954` (Mar/May 2026), then `966009737` (Jul 2026), then `1528488002`
  (`ALL_BCS_GID`, tab recreated Nov 2026). All notebooks now use `ALL_BCS_GID` (uncommitted edit of 2026-11-13), so
  the old versions read today's sheet, whose columns have changed since. Expect small fixes if re-run.
- What the date in the xlsx filename means depends on the notebook that wrote it (see table).

## Versions

| Version | Notebooks | Ribbon table | Output in `bc_df_ribbon_add/` |
|---|---|---|---|
| **2026-03-10, pre-submission** | `update_0426/` | `ribbon_processing-v2/2026-03-10_ribbon_cell_from_ribbon_schema_IDupdate.pickle` (segment IDs at ts 1773164227 = 2026-03-10) | `bc_df_with_ribbons.xlsx` (no date, saved 2026-03-20): counts only, no links. 46,421 rows, `ok` 45,738 |
| **2026-05-08, first submission** | `update_0526_first_submission/` | counts: `ribbon_processing-v2/2026-05-08_ribbon_cell_from_ribbon_schema_IDupdate.pickle` (segment IDs at 2026-05-08 10:30). Links: `ribbon_processing-v3/2026-04-27_ribbons_size.df` | `2026-05-08_bc_df_with_ribbons.xlsx` (saved 2026-05-11; the date is the segment-ID timestamp, not the run date): counts only. 46,421 rows, `ok` 45,403. **No link file was saved for this version**: `add_link_wtih_ribbons` would have written `bc_df_with_links.xlsx`, which doesn't exist, so the links were probably only pasted into the sheet |
| **2026-08-07, revision (current)** | `update_0726/` | `ribbon_processing-v3/2026-08-07_ribbons_cell.df` | `2026-08-16_bc_df_with_ribbons.xlsx` (date = run date): links (45,205) plus the count columns already in the sheet (`ribbon_count`, `ribbon_IPL_count`, `ribbon_size`). `count_size_per_cell` writes `<date>_bc_df_with_count_size.xlsx`; none is on disk, its result went straight into the sheet |

### Steps per version

- **`update_0426` / `update_0526_first_submission` (v2 ribbon schema):**
  1. `extract_BCs_from_ribbons-updateSegIDs[-final]`: looks up the root ID of each ribbon whose BC changed segment
     ID, at a fixed timestamp (CAVE lookup) -> `ribbon_processing-v2/<date>_ribbon_cell_from_ribbon_schema_IDupdate.pickle`.
  2. `extract_BCs_from_ribbons_and_add_count_to_spreadsheet-{after_update,final}`: count / IPL count / mean size per
     segment, merged onto the sheet by Latest SegID -> xlsx.
  3. `add_link_wtih_ribbons` (first submission only).

  The two versions are nearly identical copies. They differ only in the timestamp, the ribbon pickle that follows
  from it, the dated output name and one extra "Include in Resource Paper" check.
- **`update_0726` (v3 ribbon pipeline):** the segment-ID update is part of the ribbon pipeline
  (`eyewire2-ribbon-processing/notebooks/ribbons/3.2-update-cell`), so only `count_size_per_cell` and then
  `add_link_wtih_ribbons` remain.

## Known issue

`eyewire2_morphological_clustering/bc_candidates/make_bc_ribbons_links.cell_to_link` checks `len(soma_coord) != 3`
*before* parsing the coordinate string. In `batch_links` the soma coordinate is a string such as
`"44729, 40064, 2035"`, so it is replaced by `[0, 0, 0]`, and the batch links probably open at the origin instead of
the soma. Only the single-cell test, which passes parsed coordinates, is centred correctly.
