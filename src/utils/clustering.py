import numpy as np
import seaborn as sns
from matplotlib import pyplot as plt
from scipy.optimize import linear_sum_assignment
from sklearn import metrics
from sklearn.metrics.cluster import contingency_matrix

from eyewire2_morphological_clustering.utils.neuroglancer import spawn_link
from eyewire2_morphological_clustering.utils.mosaics import score_cov_merge


def check_merge_compatibility(
    label_a, label_b, df,
    cluster_col='cluster',
    hull_col='hull_diameter',
    depth_col='perc_z_005',
    # --- hull_diameter tolerances ---
    hull_atol=None,
    hull_rtol=None,
    # --- perc_z_050 tolerances ---
    depth_atol=None,
    depth_rtol=None
):
    """
    Check if two clusters are compatible for merging based on
    hull_diameter and depth, using both atol and rtol.

    Parameters
    ----------
    label_a, label_b : str or int
        Cluster labels (may contain merged IDs like "1-3-5")
    df : DataFrame
        DataFrame containing cluster assignments and features
    cluster_col : str
        Column name containing cluster labels
    hull_col : str
        Column name for hull diameter
    depth_col : str
        Column name for depth (e.g. perc_z_005)
    hull_atol : float or None
        Max absolute difference allowed for median hull_diameter
    hull_rtol : float or None
        Max relative difference allowed for median hull_diameter
    depth_atol : float or None
        Max absolute difference allowed for median depth
    depth_rtol : float or None
        Max relative difference allowed for median depth

    Returns
    -------
    compatible : bool
        True if merge is allowed, False otherwise
    """

    # Parse merged cluster labels like "1-2-5"
    clusters_a = [int(ci) for ci in str(label_a).split('-')]
    clusters_b = [int(ci) for ci in str(label_b).split('-')]

    # Masks for each cluster group
    mask_a = df[cluster_col].isin(clusters_a)
    mask_b = df[cluster_col].isin(clusters_b)

    if not mask_a.any() or not mask_b.any():
        return False

    # Median feature values
    hull_a = df.loc[mask_a, hull_col].median()
    hull_b = df.loc[mask_b, hull_col].median()

    depth_a = df.loc[mask_a, depth_col].median()
    depth_b = df.loc[mask_b, depth_col].median()

    # --- Helper function for tolerance checking ---
    def within_tolerance(val_a, val_b, atol=None, rtol=None):
        diff = abs(val_a - val_b)

        # Absolute tolerance check
        if atol is not None and diff > atol:
            return False

        # Relative tolerance check
        if rtol is not None:
            mean_val = np.mean([val_a, val_b])
            if mean_val != 0 and diff / mean_val > rtol:
                return False

        return True

    # --- Apply hull tolerances ---
    if not within_tolerance(hull_a, hull_b, atol=hull_atol, rtol=hull_rtol):
        return False

    # --- Apply depth tolerances ---
    if not within_tolerance(depth_a, depth_b, atol=depth_atol, rtol=depth_rtol):
        return False

    return True


def get_current_label(original_label, mapping):
    """Follow the mapping chain to get the current merged label."""
    current = str(original_label)  # Ensure string
    visited = set()
    while current in mapping and mapping[current] != current:
        if current in visited:
            # print(f"Warning: Circular reference detected for label {original_label}")
            break
        visited.add(current)
        current = mapping[current]
    return current


def get_merged_coverage(label, mapper_counts):
    """Sum coverages for all original clusters in a merged label."""
    # Get a template array
    cov = np.zeros_like(next(iter(mapper_counts.values())))
    for ci in str(label).split('-'):
        cluster_int = int(ci)
        if cluster_int in mapper_counts:
            cov += mapper_counts[cluster_int]
        # else:
        #    print(f"Warning: Cluster {cluster_int} not found in mapper_counts")
    return cov


def get_original_indices(label, clusters):
    """Get all original cluster indices contained in a (possibly merged) label."""
    indices = []
    for ci in str(label).split('-'):
        cluster_label = int(ci)
        for idx, orig_label in enumerate(clusters):
            if int(orig_label) == cluster_label:
                indices.append(idx)
    return indices


def compute_distance_between_labels(label_a, label_b, clusters, Z):
    """
    Compute the minimum cophenetic distance between two cluster labels.
    """
    indices_a = set(get_original_indices(label_a, clusters))
    indices_b = set(get_original_indices(label_b, clusters))

    if not indices_a or not indices_b:
        return float('inf')

    n_original = len(clusters)
    min_distance = float('inf')

    # Build cluster membership for each node
    node_members = {i: {i} for i in range(n_original)}

    for i in range(len(Z)):
        left_idx, right_idx = int(Z[i, 0]), int(Z[i, 1])
        distance = Z[i, 2]
        new_node_idx = n_original + i

        # Merge members
        node_members[new_node_idx] = node_members[left_idx] | node_members[right_idx]

        # Check if this merge connects our two label groups
        members = node_members[new_node_idx]
        has_a = bool(members & indices_a)
        has_b = bool(members & indices_b)

        if has_a and has_b:
            min_distance = min(min_distance, distance)

    return min_distance


def merge_clusters_by_coverage(
    df, clusters, Z, mapper_counts,
    cluster_col='leiden_cluster',
    hull_col='hull_diameter',
    depth_col='perc_z_005',
    max_merge_distances=[0.5, 1, 1.5, 2, 3, 4, 5, 10, 20],
    min_improvement=0.0,
    hull_atol=None, hull_rtol=None,
    depth_atol=None, depth_rtol=None,
    verbose=True
):
    """
    Hierarchical merging of clusters based on distance and coverage improvement.

    Returns
    -------
    cluster_mapping : dict
        Mapping from original cluster labels to merged labels.
    """
    # Create a mapping from original cluster labels to current (possibly merged) labels
    cluster_mapping = {str(label): str(label) for label in clusters}

    for max_dist in max_merge_distances:
        if verbose:
            print('=' * 60)
            print(f"MAX_MERGE_DISTANCE={max_dist}")
            print('=' * 60)

        merged = True
        iteration = 0
        while merged:
            merged = False
            iteration += 1

            # Get current unique cluster labels
            current_clusters = [get_current_label(label, cluster_mapping) for label in clusters]
            unique_current = list(dict.fromkeys(current_clusters))

            if len(unique_current) <= 1:
                break

            # Build all possible pairs with their distances
            candidate_pairs = []
            for i, label_a in enumerate(unique_current):
                for j, label_b in enumerate(unique_current[i + 1:], start=i + 1):
                    distance = compute_distance_between_labels(label_a, label_b, clusters, Z)
                    candidate_pairs.append((distance, label_a, label_b))

            # Sort by distance (closest first)
            candidate_pairs.sort(key=lambda x: x[0])

            # Try pairs in order of increasing distance
            for distance, left_label, right_label in candidate_pairs:
                if distance > max_dist:
                    break

                # CHECK COMPATIBILITY
                if not check_merge_compatibility(
                        left_label, right_label, df, cluster_col=cluster_col,
                        hull_col=hull_col, depth_col=depth_col,
                        hull_atol=hull_atol, hull_rtol=hull_rtol,
                        depth_atol=depth_atol, depth_rtol=depth_rtol,
                ):
                    continue

                # Sum coverages
                cov_a = get_merged_coverage(left_label, mapper_counts)
                cov_b = get_merged_coverage(right_label, mapper_counts)

                # Check merge condition
                if score_cov_merge(cov_a, cov_b, target_coverage=1, power=3) > min_improvement:
                    # Create new merged label
                    parts_a = str(left_label).split('-')
                    parts_b = str(right_label).split('-')
                    all_parts = sorted(set(map(int, parts_a + parts_b)))
                    new_label = '-'.join(map(str, all_parts))

                    # Update mapping
                    cluster_mapping[new_label] = new_label
                    cluster_mapping[str(left_label)] = new_label
                    cluster_mapping[str(right_label)] = new_label

                    if verbose:
                        print(f"Iteration {iteration}: Merged {left_label} and {right_label} (distance={distance:.4f}) -> {new_label}")
                    merged = True
                    break
    return cluster_mapping


def name_clusters_by_majority_label(
    df, cluster_col, label_col='celltype_merged',
    min_labeled_cells=10, min_frac_cells=0.6,
    verbose=True
):
    """
    Name clusters based on the dominant ground truth label within each.

    Returns
    -------
    final_mapping : dict
        Mapping from cluster ID to name (either dominant label or original ID).
    stats_df : pd.DataFrame
        Statistics for each cluster.
    """
    import pandas as pd
    cluster_stats = []
    unique_clusters = df[cluster_col].unique()

    for cluster in unique_clusters:
        cluster_data = df[df[cluster_col] == cluster]
        labeled_data = cluster_data[cluster_data[label_col].notna()]

        if len(labeled_data) >= min_labeled_cells:
            celltype_counts = labeled_data[label_col].value_counts()
            dominant_type = celltype_counts.index[0]
            proportion = celltype_counts.iloc[0] / len(labeled_data)
            cluster_stats.append({
                'cluster': cluster,
                'dominant_type': dominant_type,
                'proportion': proportion,
                'n_labeled': len(labeled_data),
                'n_total': len(cluster_data)
            })
        else:
            cluster_stats.append({
                'cluster': cluster,
                'dominant_type': None,
                'proportion': 0,
                'n_labeled': len(labeled_data),
                'n_total': len(cluster_data)
            })

    # Create mapping dictionary
    final_mapping = {}
    for stat in cluster_stats:
        cluster = stat['cluster']
        if stat['proportion'] > min_frac_cells and stat['n_labeled'] >= min_labeled_cells:
            final_mapping[cluster] = stat['dominant_type']
        else:
            final_mapping[cluster] = cluster

    stats_df = pd.DataFrame(cluster_stats)
    
    if verbose:
        print(f"Total clusters: {len(unique_clusters)}")
        print(f"Clusters renamed to cell types: {sum(isinstance(v, str) and v != k for k, v in final_mapping.items())}")
        
    return final_mapping, stats_df


def plot_confusion_matrix(y_true, y_pred):
    print(f"{metrics.rand_score(y_true, y_pred)=:.2f}")
    print(f"{metrics.adjusted_rand_score(y_true, y_pred)=:.2f}")
    print(f"{metrics.homogeneity_score(y_true, y_pred)=:.2f}")
    print(f"{metrics.completeness_score(y_true, y_pred)=:.2f}")
    print(f"{metrics.v_measure_score(y_true, y_pred)=:.2f}")
    print(f"{metrics.fowlkes_mallows_score(y_true, y_pred)=:.2f}")

    cm = contingency_matrix(y_true, y_pred)

    # ----------------------------------------
    # Hungarian algorithm to maximize diagonal
    # (convert to cost matrix by negating cm)
    # ----------------------------------------
    row_ind, col_ind = linear_sum_assignment(-cm)

    # Reorder columns (cluster labels)
    cm_reordered = cm[:, col_ind].astype(float)
    cm_reordered[cm_reordered == 0] = np.nan
    # cm_reordered /= np.sum(cm_reordered, axis=0)

    # Also reorder unique predicted labels for axis labeling
    unique_true = np.unique(y_true)
    unique_clusters = np.unique(y_pred)
    clusters_reordered = unique_clusters[col_ind]

    # ----------------------------------------
    # PLOT: Cluster → True (diagonalized)
    # Just transpose the reordered matrix
    # ----------------------------------------
    plt.figure(figsize=(12, 8))
    sns.heatmap(cm_reordered, annot=False, cmap='viridis', square=True, linecolor='lightgray', linewidths=0.1, vmin=1)
    plt.xlabel("Cluster label")
    plt.ylabel("True label")
    plt.xticks(np.arange(len(clusters_reordered)) + 0.5, clusters_reordered, fontsize=10, rotation=90)
    plt.yticks(np.arange(len(unique_true)) + 0.5, unique_true, fontsize=10, rotation=0)
    plt.show()


def detect_outliers_and_propose_clusters(
        df, neighbor_graph, type_list,
        *,
        celltype_col='celltype',
        cluster_col='leiden_cluster',
        client=None,
        outlier_frac_max=0.15,
        min_candidates=5,
        maj_cluster_count=3,
        maj_cluster_frac=0.4,
        connectivity_threshold=0.3,
        min_cluster_size =10,
):
    if client is None:
        from caveclient import CAVEclient
        client = CAVEclient(datastack_name='stroeh_mouse_retina')

    # --- Precompute cross-tab needed for majority cluster test ---
    ct_cluster = df.groupby([cluster_col, celltype_col]).size()
    cluster_totals = df.groupby(cluster_col).size()

    # Track which clusters have been assigned to a cell type
    covered_clusters = set()

    # -------- Handle uncovered clusters --------
    print("\n" + "=" * 80)
    print("KNOWN CELL TYPES")
    print("=" * 80)

    for label in type_list:
        df_ct = df[df[celltype_col] == label]

        # -------- Outlier detection --------
        counts = df_ct.groupby(cluster_col).size()
        total = len(df_ct)
        singletons = counts[counts == 1].index.tolist()
        rare_pct = counts[counts / total < outlier_frac_max].index.tolist()
        outlier_clusters = set(singletons + rare_pct)

        # -------- Collect IDs --------
        all_ids = set(df_ct.index.astype(str))
        bad_ids = set(df_ct[df_ct[cluster_col].isin(outlier_clusters)].index.astype(str))
        good_ids = all_ids - bad_ids

        # -------- Conservative Majority-cluster detection --------
        majority_clusters = []
        for cluster in cluster_totals.index:
            tot = cluster_totals.loc[cluster]
            ct_count = ct_cluster.get((cluster, label), 0)

            # Accept if EITHER condition is met
            if ct_count >= maj_cluster_count or ct_count / tot > maj_cluster_frac:
                majority_clusters.append(cluster)

        # Track covered clusters
        covered_clusters.update(majority_clusters)

        # -------- HIGH CONFIDENCE Candidate collection --------
        df_maj = df[df[cluster_col].isin(majority_clusters)]

        # Start with unlabeled cells in majority clusters
        candidate_ids = set(
            df_maj[~df_maj.is_labelled].index.astype(str)
        )

        # -------- RELABELING --------
        # For each majority cluster, check if there are mislabeled cells
        relabel_candidates = set()

        for cluster in majority_clusters:
            df_cluster = df[df[cluster_col] == cluster]

            # Count cells of current label in this cluster
            current_label_count = len(df_cluster[(df_cluster.is_labelled) & (df_cluster[celltype_col] == label)])

            # Get cells with OTHER labels in this cluster
            other_labeled = df_cluster[(df_cluster.is_labelled) & (df_cluster[celltype_col] != label)]
            other_labeled_count = len(other_labeled)

            # If current label outnumbers other labels, propose relabeling
            if current_label_count > other_labeled_count:
                relabel_candidates.update(other_labeled.index.astype(str))

        candidate_ids.update(relabel_candidates)

        # -------- OPTIONAL: Very conservative graph-based addition --------
        df_ = df.reset_index()

        if len(candidate_ids) < min_candidates:
            # CRITICAL: Only use GOOD cells (not outliers) as evidence
            # Use bad_ids (outliers) only if no good cells exist
            if len(good_ids) > 0:
                label_mask = df_.index.isin([df.index.get_loc(i) for i in good_ids])
            else:
                # Fallback: use all labeled cells of this type if no good cells
                label_mask = df_[celltype_col] == label

            label_indices = df_[label_mask].index
            unlabeled_mask = ~df.is_labelled

            nearest_candidates = set()

            for idx in label_indices:
                neighbors = neighbor_graph[idx].nonzero()[1]
                weights = neighbor_graph[idx].data

                # Count votes from labeled cells
                neighbor_votes = {}
                for neigh_idx, weight in zip(neighbors, weights):
                    if unlabeled_mask.iloc[neigh_idx]:
                        cell_id = str(df.index[neigh_idx])
                        if weight >= connectivity_threshold:
                            neighbor_votes[cell_id] = neighbor_votes.get(cell_id, 0) + weight

                for cell_id, total_weight in neighbor_votes.items():
                    if len(label_indices) > 3:
                        # Only add candidates with strong cumulative evidence
                        # Require either: high total weight OR multiple connections
                        if total_weight >= 1.0:  # Sum of weights from multiple connections
                            nearest_candidates.add(cell_id)
                    else:
                        nearest_candidates.add(cell_id)

            if len(nearest_candidates) > 0:
                candidate_ids.update(nearest_candidates)

        # -------- CROSS-CHECK: Remove candidates that have stronger evidence elsewhere --------
        # Skip cross-check if we have few candidates (not worth the compute)
        if len(candidate_ids) > 10:
            # Precompute connectivity for ALL candidates at once (vectorized)
            candidate_indices = [df.index.get_loc(cid) for cid in candidate_ids]

            # Get connectivity to current label (using GOOD cells only)
            if len(good_ids) > 0:
                current_label_indices = [df.index.get_loc(i) for i in good_ids]
            else:
                current_label_mask = df_[celltype_col] == label
                current_label_indices = df_[current_label_mask].index.tolist()

            # Extract submatrix: candidates x current_label cells
            connectivity_matrix = neighbor_graph[candidate_indices, :][:, current_label_indices]
            connectivity_to_current = np.array(connectivity_matrix.sum(axis=1)).flatten()

            # Check against other labels
            final_candidates = set()
            for i, cand_id in enumerate(candidate_ids):
                is_best_match = True
                current_conn = connectivity_to_current[i]

                # Quick check: only compare to other labels if worth it
                if current_conn > 0:
                    for other_label in type_list:
                        if other_label == label:
                            continue

                        other_mask = df_[celltype_col] == other_label
                        other_indices = df_[other_mask].index.tolist()

                        if len(other_indices) == 0:
                            continue

                        # Get connectivity to other label
                        cand_idx = candidate_indices[i]
                        other_conn = neighbor_graph[cand_idx, other_indices].sum()

                        if other_conn > current_conn * 1.5:
                            is_best_match = False
                            break

                if is_best_match:
                    final_candidates.add(cand_id)

            candidate_ids = final_candidates
        # else: skip cross-check for small candidate sets

        # -------- Print summary + link --------
        n_unlabeled = np.sum(~df.loc[list(candidate_ids)].is_labelled)
        n_relabel = np.sum(df.loc[list(candidate_ids)].is_labelled)

        print(f"\n{label:30s} | n_sus = {len(bad_ids):5d} = {len(bad_ids) / np.maximum(1, len(df_ct)):5.0%} "
              f"| candidates = {len(candidate_ids):5d} (unlab:{n_unlabeled} + relab:{n_relabel})")
        print(
            spawn_link(
                client=client,
                ids=[list(bad_ids), list(good_ids), list(candidate_ids)],
                names=[f'Outliers: {label}', f'Normal: {label}', f'Candidates: {label}'],
                colors=["Reds", "Greens", "Blues"],
                visibles=[True, False, False],
            )
        )

    # -------- Handle uncovered clusters --------
    print("\n" + "=" * 80)
    print("UNCOVERED CLUSTERS (proposed new cell types)")
    print("=" * 80)

    uncovered_clusters = set(cluster_totals.index) - covered_clusters

    for cluster in sorted(uncovered_clusters):
        df_cluster = df[df[cluster_col] == cluster]

        if len(df_cluster) < min_cluster_size:
            continue

        cluster_ids = set(df_cluster.index.astype(str))
        labeled_cells = df_cluster[df_cluster.is_labelled & df_cluster[celltype_col].notnull()]
        unlabeled_cells = df_cluster[~(df_cluster.is_labelled & df_cluster[celltype_col].notnull())]

        # Skip if cluster is mostly labeled
        if (len(labeled_cells) / len(df_cluster) > 0.5) and len(type_list):
            continue

        # Generate a proposed name
        if len(labeled_cells) > 0:
            label_counts = df_cluster.loc[df_cluster[celltype_col].notnull(), celltype_col].value_counts()
            top_label = label_counts.index[0]
            proposed_name = f"L{cluster}_like_{top_label}?"
        else:
            top_label = None
            proposed_name = f"L{cluster}_novel"
        candidate_ids = list(cluster_ids)

        print(f"\n{proposed_name:30s} | cluster = {cluster} | size = {len(cluster_ids):5d} "
              f"| unlabeled = {len(unlabeled_cells):5d}")

        print(
            spawn_link(
                client=client,
                ids=[list(candidate_ids)],
                names=[proposed_name],
                colors=["Greens"],
                visibles=[True],
            )
        )
