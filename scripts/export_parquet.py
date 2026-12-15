"""Convert the initial BC clustering export (pickle) to a trimmed parquet for the HF dataset.

Source: `df_train2` saved by notebooks/clustering/BC_clustering_resource_paper.ipynb (last cell,
time stamp 2026-02-06-11h) to `database-exports/bc_clustering/df_bc_2026-02-06-11h.pickle`.

Keeps only what the clustering used or produced; drops sheet bookkeeping, unused MorphoPy stats,
server paths and QC flags that are constant in this table (every row passed QC).

Usage:
    uv run python scripts/export_parquet.py <pickle> <out_dir>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from data_io import restore_numpy_arrays, serialize_numpy_arrays

FEATURES = (
        [f"z-PC{i}" for i in range(12)]
        + ['log_z_dens_sum', 'log_hull_diameter', 'log_hull_perimeter', 'log_n_ribbons', 'log_tips',
           'log_radius_mean', 'log_radius_median', 'log_radius_std', 'log_radius_q5', 'log_radius_q95']
)

COLUMNS = (
        # human labels (sheet 2026-01-23); celltype_merged is null if unlabelled
        ['celltype_merged', 'is_labelled']
        # positions: skeleton soma (all cells) and annotated soma (sheet, few cells; sets field_bounds)
        + ['soma_x_um', 'soma_y_um', 'soma_z_um', 'soma_annot_x_um', 'soma_annot_y_um', 'soma_annot_z_um']
        # raw morphology behind the features and the QC filters
        + ['height', 'hull_diameter', 'hull_perimeter', 'hull_points', 'n_ribbons', 'tips',
           'radius_mean', 'radius_median', 'radius_std', 'radius_q5', 'radius_q95']
        # z-profile (DensityZ z_dens_id=3) and its percentiles; weights = FPCA sample weights
        + ['z_dens', 'z_dens_sum', 'perc_z_002', 'perc_z_005', 'perc_z_025', 'perc_z_050', 'perc_z_075',
           'perc_z_095', 'perc_z_098', 'weights']
        # features (raw) and normalised + weighted features (input of Leiden / dendrogram)
        + FEATURES + ['norm-' + f for f in FEATURES]
        # clustering outputs
        + ['tsne_d0', 'tsne_d1', 'leiden_cluster', 'leiden_fine_cluster', 'merged_cluster_str',
           'merged_cluster', 'final_cluster']
)


def main(src, out_dir):
    src = Path(src)
    df = pd.read_pickle(src)
    stamp = src.stem.removeprefix('df_bc_')

    feat_names = list(pd.read_csv(src.with_name(f'df_bc_feat_names_{stamp}.csv'), index_col=0).columns)
    assert feat_names == FEATURES, feat_names
    assert df.include_in_clustering.all() and df.is_train_set.all() and not df.req_proofreading2.any()

    out = df[COLUMNS].copy()
    out.index = out.index.astype(np.int64)
    out.index.name = 'cell'

    fp = Path(out_dir) / f'df_bc_clustering_{stamp}.parquet'
    # arrays -> nested lists (list<double>, list<list<double>>), as in df_all_neurons
    serialize_numpy_arrays(out).to_parquet(fp)

    # exact round trip check (float32 arrays come back as float64 with identical values)
    back = restore_numpy_arrays(pd.read_parquet(fp))
    assert back.index.equals(out.index)
    for c in COLUMNS:
        if c in ['hull_points', 'z_dens']:
            assert all(np.array_equal(a, b) for a, b in zip(back[c], out[c])), c
        else:
            pd.testing.assert_series_equal(back[c], out[c], check_dtype=False)
    print(f'{fp}: {out.shape}, {fp.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    main(*sys.argv[1:3])
