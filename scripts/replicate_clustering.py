"""Replicate the initial BC clustering from the exported dataframe (see data_config.yaml).

Re-runs notebooks/clustering/BC_clustering_resource_paper.ipynb from the normalised features on,
with the frozen utils in src/utils and the parameters of the notebook (cells 103-129):

  A. From the stored coarse/fine Leiden labels: coverage-based split, dendrogram, coverage-based
     merging and majority naming. Deterministic, so it must match exactly.
  B. From the normalised features: coarse (k=20, res=1) and fine (k=10, res=5) Leiden, then A.

Not replicable from this table: FPCA/normalisation (fit on 41,801 cells incl. the 220 outliers),
the first Leiden round + outlier removal (outliers not exported), the classifier, and t-SNE
(visualisation only).

Usage:
    uv run python scripts/replicate_clustering.py
"""
import importlib.util
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.metrics import adjusted_rand_score

from data_io import restore_numpy_arrays

REPO = Path(__file__).resolve().parents[1]
UTILS = REPO / 'src' / 'utils'

FEATURES = (
        [f"z-PC{i}" for i in range(12)]
        + ['log_z_dens_sum', 'log_hull_diameter', 'log_hull_perimeter', 'log_n_ribbons', 'log_tips',
           'log_radius_mean', 'log_radius_median', 'log_radius_std', 'log_radius_q5', 'log_radius_q95']
)
# printed by the notebook (cell 110)
FIELD_BOUNDS_NB = (14.927999999999997, 1142.91, 106.17599999999999, 1156.66)
# notebook cell 123
MERGE_KWS = dict(hull_atol=None, hull_rtol=0.3, depth_atol=4, depth_rtol=None)


def load_utils():
    """Import the frozen utils without editing them: they import from the old package name."""
    pkg = types.ModuleType('eyewire2_morphological_clustering')
    sub = types.ModuleType('eyewire2_morphological_clustering.utils')
    ng = types.ModuleType('eyewire2_morphological_clustering.utils.neuroglancer')
    ng.spawn_link = None  # only used for links, needs CAVE
    sys.modules.update({pkg.__name__: pkg, sub.__name__: sub, ng.__name__: ng})
    mods = {}
    for name in ['mosaics', 'dendrogram', 'clustering']:  # order: clustering imports mosaics
        spec = importlib.util.spec_from_file_location(f'{sub.__name__}.{name}', UTILS / f'{name}.py')
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        mods[name] = mod
    return mods['mosaics'], mods['dendrogram'], mods['clustering']


mosaics, dendrogram, clustering = load_utils()


def load_df():
    cfg = yaml.safe_load((REPO / 'data_config.yaml').read_text())
    df = restore_numpy_arrays(pd.read_parquet((REPO / cfg['bc_clustering_df']).resolve()))
    df.index = df.index.astype(str)  # as in the notebook
    return df


def get_field_bounds(df):
    return (df.soma_annot_x_um.min() - 50, df.soma_annot_x_um.max() + 50,
            df.soma_annot_y_um.min() - 50, df.soma_annot_y_um.max() + 50)


def cluster_from_leiden(df, coarse, fine, verbose=False):
    """Notebook cells 111-129: split, merge and name clusters given coarse/fine Leiden labels."""
    df = df.copy()
    df['leiden_cluster'] = np.asarray(coarse)
    df['leiden_fine_cluster'] = np.asarray(fine)
    field_bounds = get_field_bounds(df)

    _, _, mapper_counts = mosaics.compute_mosaics(df, group_col='leiden_cluster', plot=False,
                                                  field_bounds=field_bounds)
    types_to_split = [k for k, v in mapper_counts.items() if np.mean(v[v > 0]) > 1.5]
    for typ in types_to_split:
        idx = df.leiden_cluster == typ
        df.loc[idx, 'leiden_cluster'] = 1000 + df.loc[idx, 'leiden_fine_cluster']
    if types_to_split:
        _, _, mapper_counts = mosaics.compute_mosaics(df, group_col='leiden_cluster', plot=False,
                                                      field_bounds=field_bounds)

    cd = dendrogram.ClusterDendrogram(data=df[['norm-' + f for f in FEATURES]].values,
                                      cluster_labels=df.leiden_cluster, feature_names=FEATURES)
    cd.compute_cluster_averages(log_transform=False)
    cd.filter_features(verbose=False)
    cd.compute_distance_matrix(metric='euclidean')
    cd.hierarchical_cluster(method='average')

    cluster_mapping = clustering.merge_clusters_by_coverage(
        df=df, clusters=cd.clusters, Z=cd.Z, mapper_counts=mapper_counts, cluster_col='leiden_cluster',
        hull_col='hull_diameter', depth_col='perc_z_005', verbose=verbose, **MERGE_KWS)
    df['merged_cluster_str'] = df.leiden_cluster.apply(lambda x: clustering.get_current_label(x, cluster_mapping))
    df['merged_cluster'] = df['merged_cluster_str'].astype('category').cat.codes

    names, stats = clustering.name_clusters_by_majority_label(
        df=df, cluster_col='merged_cluster', label_col='celltype_merged', min_labeled_cells=10,
        min_frac_cells=0.6, verbose=verbose)
    df['final_cluster'] = df['merged_cluster'].map(names).astype(str)
    return df, types_to_split, stats


def leiden(X):
    """Notebook cell 103."""
    import scanpy as sc
    adata = sc.AnnData(X)
    sc.pp.neighbors(adata, n_neighbors=20)
    sc.tl.leiden(adata, resolution=1, flavor="igraph", n_iterations=2, key_added="leiden")
    sc.pp.neighbors(adata, n_neighbors=10)
    sc.tl.leiden(adata, resolution=5, flavor="igraph", n_iterations=2, key_added="leiden_fine")
    return adata.obs['leiden'].astype(int).to_numpy(), adata.obs['leiden_fine'].astype(int).to_numpy()


def same_partition(a, b):
    """True if a and b are the same partition up to relabelling."""
    ct = pd.crosstab(np.asarray(a), np.asarray(b))
    return bool(((ct > 0).sum(axis=0) == 1).all() and ((ct > 0).sum(axis=1) == 1).all())


def compare(name, new, ref):
    exact = bool(np.array_equal(np.asarray(new).astype(str), np.asarray(ref).astype(str)))
    print(f'  {name:22s} exact={exact!s:5s} same_partition={same_partition(new, ref)!s:5s} '
          f'ARI={adjusted_rand_score(ref, new):.4f}')
    return exact


def main():
    df = load_df()
    print(f'Loaded {df.shape}')
    assert np.allclose(get_field_bounds(df), FIELD_BOUNDS_NB)

    # coarse labels before the split: split cells carry 1000 + fine label
    split = df.leiden_cluster >= 1000
    missing = sorted(set(range(df.leiden_cluster[~split].max() + 1)) - set(df.leiden_cluster[~split]))
    assert len(missing) == 1, missing  # exactly one coarse cluster was split
    coarse_ref = df.leiden_cluster.where(~split, missing[0]).to_numpy()
    fine_ref = df.leiden_fine_cluster.to_numpy()
    print(f'Stored: {len(np.unique(coarse_ref))} coarse clusters (cluster {missing[0]} split), '
          f'{len(np.unique(fine_ref))} fine, {df.final_cluster.nunique()} final')

    print('\nA. From the stored Leiden labels')
    out, types_to_split, _ = cluster_from_leiden(df, coarse_ref, fine_ref, verbose=True)
    print(f'  types_to_split={types_to_split}')
    ok = [compare(c, out[c], df[c]) for c in
          ['leiden_cluster', 'merged_cluster_str', 'merged_cluster', 'final_cluster']]
    print('  -> A replicated exactly' if all(ok) else '  -> A DIFFERS')

    print('\nB. From the normalised features (Leiden re-run)')
    coarse, fine = leiden(df[['norm-' + f for f in FEATURES]].values)
    print(f'  {len(np.unique(coarse))} coarse, {len(np.unique(fine))} fine clusters')
    compare('coarse leiden', coarse, coarse_ref)
    compare('fine leiden', fine, fine_ref)
    out_b, types_to_split, _ = cluster_from_leiden(df, coarse, fine)
    print(f'  types_to_split={types_to_split}')
    compare('final_cluster', out_b.final_cluster, df.final_cluster)
    ct = pd.crosstab(df.final_cluster.rename('stored'), out_b.final_cluster.rename('replicated'))
    print('\n  stored vs replicated final clusters:')
    print(ct.loc[:, (ct > 0).any()].to_string())


if __name__ == '__main__':
    main()
