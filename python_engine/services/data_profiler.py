import polars as pl
import os

def profile_dataset(file_path: str) -> dict:
    """
    Scans CSV or Excel dataset using Polars lazy evaluation where possible,
    extracting column types, null counts, unique counts, and sample rows.
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.csv':
        lf = pl.scan_csv(file_path, infer_schema_length=1000, ignore_errors=True)
    elif ext in ('.xlsx', '.xls'):
        # Polars reads excel into memory then converts to lazy
        lf = pl.read_excel(file_path).lazy()
    else:
        raise ValueError(f"Unsupported file format: {ext}")

    schema = lf.schema
    col_names = list(schema.keys())
    
    # Compute row count
    row_count = lf.select(pl.len()).collect().item()
    col_count = len(col_names)
    
    # Sample rows (first 5)
    sample_df = lf.head(5).collect()
    sample_rows = sample_df.to_dicts()
    
    # Per-column profiling stats
    col_meta = []
    if row_count > 0:
        # Build aggregation expressions for null counts and n_unique
        select_exprs = []
        for col in col_names:
            select_exprs.append(pl.col(col).null_count().alias(f"{col}__nulls"))
            select_exprs.append(pl.col(col).n_unique().alias(f"{col}__unique"))
            
        stats_df = lf.select(select_exprs).collect()
        stats_dict = stats_df.to_dicts()[0]
        
        for col in col_names:
            dtype_str = str(schema[col])
            null_count = stats_dict.get(f"{col}__nulls", 0)
            unique_count = stats_dict.get(f"{col}__unique", 0)
            null_pct = round((null_count / row_count) * 100, 2) if row_count > 0 else 0.0
            
            # Sample values for preview
            samples = [str(r.get(col)) for r in sample_rows if r.get(col) is not None][:3]
            
            col_meta.append({
                "name": col,
                "dtype": dtype_str,
                "null_count": null_count,
                "null_pct": null_pct,
                "unique_count": unique_count,
                "sample_values": samples
            })
            
    return {
        "row_count": row_count,
        "col_count": col_count,
        "col_meta": col_meta,
        "sample_rows": sample_rows
    }
