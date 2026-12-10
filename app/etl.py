import os
from datetime import date

import boto3
import pandas as pd

SOURCE_URL = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv"
BUCKET = os.environ["BUCKET"]

# Extract
df = pd.read_csv(SOURCE_URL)
print(f"Loaded {len(df)} rows")

# Transform
df["tip_pct"] = (df["tip"] / df["total_bill"] * 100).round(1)
summary = (
    df.groupby("day")
    .agg(parties=("size", "count"), avg_bill=("total_bill", "mean"), avg_tip_pct=("tip_pct", "mean"))
    .round(2)
    .reset_index()
)
print(summary)

# Load
os.makedirs("output", exist_ok=True)
stamp = date.today().isoformat()
clean_path = f"output/tips_clean_{stamp}.csv"
summary_path = f"output/tips_summary_{stamp}.csv"
df.to_csv(clean_path, index=False)
summary.to_csv(summary_path, index=False)

s3 = boto3.client("s3")
for path in (clean_path, summary_path):
    s3.upload_file(path, BUCKET, path)
    print(f"Uploaded s3://{BUCKET}/{path}")