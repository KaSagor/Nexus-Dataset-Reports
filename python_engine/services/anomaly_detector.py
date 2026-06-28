import polars as pl

def detect_anomalies(file_path: str, col_meta: list) -> list[dict]:
    """
    Detects statistical anomalies across numeric columns using Z-Score (|Z| > 3)
    and IQR outlier fences.
    """
    ext = file_path.split('.')[-1].lower()
    if ext == 'csv':
        lf = pl.scan_csv(file_path, infer_schema_length=1000, ignore_errors=True)
    else:
        lf = pl.read_excel(file_path).lazy()

    # Identify numeric columns
    numeric_cols = [
        c["name"] for c in col_meta
        if any(t in c["dtype"].lower() for t in ('int', 'float', 'decimal', 'numeric'))
    ]

    if not numeric_cols:
        return []

    anomalies = []
    
    for col in numeric_cols:
        # Compute mean, std, Q1, Q3 via Polars
        stats = lf.select([
            pl.col(col).mean().alias("mean"),
            pl.col(col).std().alias("std"),
            pl.col(col).quantile(0.25).alias("q1"),
            pl.col(col).quantile(0.75).alias("q3")
        ]).collect().to_dicts()[0]

        mean = stats["mean"]
        std = stats["std"]
        q1 = stats["q1"]
        q3 = stats["q3"]

        if mean is None or std is None or std == 0:
            continue

        iqr = (q3 - q1) if (q1 is not None and q3 is not None) else 0
        lower_fence = q1 - 1.5 * iqr if iqr > 0 else None
        upper_fence = q3 + 1.5 * iqr if iqr > 0 else None

        # Filter outlier rows
        outlier_filter = (
            (pl.col(col) - mean).abs() / std > 3.0
        )
        if lower_fence is not None and upper_fence is not None:
            outlier_filter = outlier_filter | (pl.col(col) < lower_fence) | (pl.col(col) > upper_fence)

        outlier_df = lf.filter(outlier_filter).select([pl.col(col)]).head(50).collect()
        
        for row in outlier_df.to_dicts():
            val = row[col]
            if val is not None:
                z_score = round((val - mean) / std, 2)
                anomalies.append({
                    "column": col,
                    "value": val,
                    "z_score": z_score
                })

    return anomalies
