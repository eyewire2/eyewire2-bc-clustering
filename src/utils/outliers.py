import numpy as np
from matplotlib import pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.decomposition import PCA


def detect_outliers_by_thresholds(df, group_col, data_col='hull_perimeter', thresholds=[(3, 'high'), (2.5, 'med'), (2, 'low')]):
    """
    Detect outliers in each group using median +/- multiple of IQR.
    
    Returns
    -------
    ood_lvl : dict
        Mapping from severity (e.g., 'high_large') to list of cell IDs.
    """
    group_names = np.unique(df[group_col])
    ood_lvl = dict()
    
    # Initialize ood_lvl keys
    for _, name in thresholds:
        ood_lvl[f'{name}_large'] = []
        ood_lvl[f'{name}_small'] = []

    for group_name in group_names:
        df_ct = df[df[group_col] == group_name]
        values = df_ct[data_col]
        md = np.median(values)
        iqr = np.percentile(values, q=75) - np.percentile(values, q=25)
        
        assigned_large = np.zeros(len(df_ct), dtype=bool)
        assigned_small = np.zeros(len(df_ct), dtype=bool)

        for factor, name in thresholds:
            high_thresh = md + factor * iqr
            low_thresh = md - factor * iqr
            
            is_large = (values > high_thresh) & (~assigned_large)
            is_small = (values < low_thresh) & (~assigned_small)
            
            ood_lvl[f'{name}_large'] += list(df_ct[is_large].index.values)
            ood_lvl[f'{name}_small'] += list(df_ct[is_small].index.values)
            
            assigned_large |= is_large
            assigned_small |= is_small
            
    return ood_lvl
def detect_outliers_zscore(data, threshold=2):
    """Detect outliers using Z-score method"""
    data = data.squeeze()
    z_scores = np.abs(stats.zscore(data))
    return np.where(z_scores > threshold)[0]


def detect_and_plot_outliers(df, group_col='label1', data_col='z_profile_norm'):
    outlier_cells = dict()

    for group, df_group in df.groupby(group_col):
        if len(df_group) <= 2:
            continue

        pca_outlier = PCA(n_components=1)
        X_outlier = pca_outlier.fit_transform(np.vstack(df_group[data_col])).T
        outlier_pc = X_outlier[0]
        outlier_is = detect_outliers_zscore(outlier_pc)

        if len(outlier_is) > 0:
            outlier_cells_group = list(df_group.iloc[outlier_is].index.astype(int))
            print("="*60)
            print(group, '?', outlier_cells_group)
            print(list(df_group.index.astype(int))[:10])

            outlier_cells[group] = outlier_cells_group

            bins = np.linspace(X_outlier.min() - 0.1, X_outlier.max() + 0.1, 11, endpoint=True)
            plt.figure(figsize=(10, 1.5))
            title = f"{group} n={len(outlier_pc)}\nn={len(outlier_cells_group)}: {outlier_cells_group[:3]}"
            if len(outlier_cells_group) > 3:
                title = title[:-1] + ', ...]'
            plt.title(title)
            sns.histplot(outlier_pc, color='gray', label='Data', bins=bins)
            sns.histplot(outlier_pc[outlier_is], color='r', label='Outlier', alpha=.5, bins=bins)
            plt.legend()
            plt.show()
            print("=" * 60)

    return outlier_cells