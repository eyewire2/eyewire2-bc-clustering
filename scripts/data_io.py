"""
Parquet-safe serialization of numpy-array columns (hull points, z-profiles).
Copied from eyewire2-datajoint/eyewire2_datajoint/utils/data_io.py (serialize_numpy_arrays,
restore_numpy_arrays), the convention of the eyewire2-data parquets; duplicated so this repo stays
independent.
"""
import numpy as np
import pandas as pd


def serialize_numpy_arrays(df):
    """Serialize multi-dimensional numpy arrays in dataframe columns for storage in parquet."""
    df_serialized = df.copy()

    for col in df_serialized.columns:
        if df_serialized[col].dtype == "object":
            # Check if this column contains numpy arrays
            sample_non_null = df_serialized[col].dropna()
            if len(sample_non_null) > 0:
                first_val = sample_non_null.iloc[0]
                if isinstance(first_val, np.ndarray):
                    print(f"Serializing numpy arrays in column: {col}")
                    # Convert numpy arrays to nested lists - needed to save N-dimensional arrays to parquet
                    df_serialized[col] = [x.tolist() if isinstance(x, np.ndarray) else x for x in df_serialized[col]]
                elif isinstance(first_val, list) and any(isinstance(v, np.ndarray) for v in first_val):
                    print(f"Serializing list-of-arrays in column: {col}")
                    # Lists of numpy arrays with mixed dtypes (e.g. float32 vs float64) cause ArrowInvalid.
                    # Convert each inner array to a plain Python list so PyArrow sees a uniform type.
                    df_serialized[col] = [
                        [x.tolist() if isinstance(x, np.ndarray) else x for x in val]
                        if isinstance(val, list) else val
                        for val in df_serialized[col]
                    ]

    return df_serialized


def restore_numpy_arrays(df, verbose=False):
    """Automatically detect and restore numpy arrays from nested structures."""
    df_restored = df.copy()

    def is_nested_array_structure(val):
        """Check if a value is a nested array structure that should be converted to numpy array."""

        # Check for numpy object arrays containing other arrays (from parquet loading)
        if isinstance(val, np.ndarray) and val.dtype == object:
            # Check if it contains arrays
            if val.size > 0:
                flat_val = val.flatten()
                for item in flat_val:
                    if isinstance(item, (np.ndarray, list)):
                        return True

        # Check for nested lists
        if isinstance(val, list) and len(val) > 0:
            # Check if it's a nested list (list of lists)
            if isinstance(val[0], (list, np.ndarray)):
                return True

        return False

    def convert_to_numpy_array(val):
        """Convert nested structure to proper numpy array."""

        # Handle numpy object arrays (from parquet)
        if isinstance(val, np.ndarray) and val.dtype == object:
            try:
                return np.array([convert_to_numpy_array(item) for item in val])
            except Exception:
                try:
                    nested_list = [item.tolist() if isinstance(item, np.ndarray) else item for item in val]
                    return np.array(nested_list)
                except Exception:
                    return val

        # Handle nested lists
        if isinstance(val, list):
            try:
                return np.array(val)
            except Exception:
                return val

        if val is None or pd.isna(val):
            return val

        return val

    for col in df_restored.columns:
        if df_restored[col].dtype == "object":
            # Check if this column contains nested array structures
            sample_non_null = df_restored[col].dropna()
            if len(sample_non_null) > 0:
                first_val = sample_non_null.iloc[0]
                if is_nested_array_structure(first_val):
                    if verbose:
                        print(f"Restoring numpy arrays in column: {col}")
                    df_restored[col] = [convert_to_numpy_array(x) for x in df_restored[col]]

    return df_restored


