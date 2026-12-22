# Customer segments from purchase history

How do active repeat customers differ from occasional buyers? This exercise converts simulated receipts into recency, frequency and monetary features, then describes the resulting groups in the original units.

The example groups 18 synthetic customers into 3 segments. The silhouette score is 0.923.

## Run the example

Use Python 3.11 or 3.12 in a virtual environment. Run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python segments.py
python segments.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](segments.py) · [Tests](test_segments.py)

## How it works

Each sale contains receipt ID, pseudonymous buyer, date and amount in one currency. Ignore events after the snapshot. Aggregate days since last purchase, order count and total paid. Apply log1p, standardize, fit K-means with multiple starts and select a cluster count using the silhouette score. Report median features per segment.

## Interpretation and limits

All receipts are invented. A silhouette score describes separation inside this sample. Check temporal stability on new snapshots before using clusters. The input assumes completed positive purchases and excludes returns.

Author · Cedric Singa
