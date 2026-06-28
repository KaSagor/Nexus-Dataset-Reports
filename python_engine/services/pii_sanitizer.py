import re
import hashlib
from collections import defaultdict

PII_PATTERNS = {
    "phone": re.compile(r"\b(?:\+88)?01[3-9]\d{8}\b"),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.\w{2,}\b"),
    "nid": re.compile(r"\b\d{10,17}\b"),
    "name_col": re.compile(r"(customer|client|holder|agent|name|user)", re.IGNORECASE)
}

def mask_value(value: str, label: str) -> str:
    h = hashlib.sha256(str(value).encode()).hexdigest()[:6].upper()
    return f"{label}_{h}"

def sanitize_sample_rows(rows: list[dict], col_names: list[str]) -> list[dict]:
    pii_cols = {col for col in col_names if PII_PATTERNS["name_col"].search(col)}
    clean_rows = []
    
    for row in rows:
        clean_row = {}
        for k, v in row.items():
            v_str = str(v)
            if k in pii_cols:
                clean_row[k] = mask_value(v_str, "Client")
            elif PII_PATTERNS["phone"].search(v_str):
                clean_row[k] = mask_value(v_str, "Phone")
            elif PII_PATTERNS["email"].search(v_str):
                clean_row[k] = mask_value(v_str, "Email")
            elif PII_PATTERNS["nid"].search(v_str):
                clean_row[k] = mask_value(v_str, "ID")
            else:
                clean_row[k] = v
        clean_rows.append(clean_row)
    return clean_rows

def bucket_anomalies(anomalies: list[dict]) -> list[dict]:
    buckets = defaultdict(list)
    for a in anomalies:
        buckets[a["column"]].append(a["z_score"])

    result = []
    for col, scores in buckets.items():
        avg_z = sum(abs(s) for s in scores) / len(scores) if scores else 0
        severity = "High" if avg_z > 5 else "Medium" if avg_z > 3.5 else "Low"
        result.append({
            "column": col,
            "count": len(scores),
            "severity": severity,
            "summary": f"Detected {len(scores)} outliers (avg |Z|={avg_z:.2f}, severity={severity})"
        })
    return result
