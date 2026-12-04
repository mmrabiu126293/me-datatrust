import hashlib
import json
import sys

import pandas as pd
from sklearn.ensemble import IsolationForest


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    p = path.lower()
    if p.endswith(".csv"):
        return pd.read_csv(path)
    if p.endswith(".json"):
        return pd.read_json(path)
    raise SystemExit("Only .csv and .json files are supported")


def analyse(path):
    df = load(path)
    dup = df.duplicated(keep="first")
    missing = df.isna().sum()

    report = {
        "dataset_sha256": sha256_file(path),
        "rows": int(len(df)),
        "columns": [str(c) for c in df.columns],
        "duplicate_rows": int(dup.sum()),
        "duplicate_row_indexes": [int(i) for i in df.index[dup][:20]],
        "missing_total": int(missing.sum()),
        "missing_by_column": {str(k): int(v) for k, v in missing.items() if v > 0},
    }

    num = df.select_dtypes(include="number").dropna(axis=1, how="all")
    num = num.drop(columns=[c for c in num.columns if str(c).lower() == "id" or str(c).lower().endswith("_id")], errors="ignore")
    if num.shape[1] == 0 or len(df) < 5:
        report["anomaly_check"] = {
            "method": "IsolationForest",
            "status": "skipped",
            "reason": "needs at least 5 rows and 1 numeric column",
        }
    else:
        X = num.fillna(num.median())
        model = IsolationForest(n_estimators=100, contamination="auto", random_state=42)
        flags = model.fit_predict(X)
        med = num.median()
        mad = (num - med).abs().median().replace(0, float("nan"))
        robust_z = 0.6745 * (num - med) / mad
        far = (robust_z.abs() > 3.5).any(axis=1).to_numpy()
        idx = [int(i) for i in X.index[(flags == -1) & far]]
        report["anomaly_check"] = {
            "method": "IsolationForest",
            "status": "done",
            "numeric_columns": [str(c) for c in num.columns],
            "contamination": "auto",
            "confirmed_by": "robust z-score (median/MAD) above 3.5",
            "random_state": 42,
            "anomalous_rows": len(idx),
            "anomalous_row_indexes": idx[:20],
        }
    return report


def main():
    if len(sys.argv) < 2:
        print("Usage: python quality_check.py <file.csv|file.json> [report.json]")
        sys.exit(1)
    path = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "report.json"

    report = analyse(path)
    data = json.dumps(report, sort_keys=True, separators=(",", ":")).encode("utf-8")
    with open(out, "wb") as f:
        f.write(data)

    print(json.dumps(report, sort_keys=True, indent=2))
    print("Report file:", out)
    print("Report SHA-256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
