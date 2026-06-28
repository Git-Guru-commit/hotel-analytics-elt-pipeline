# Hotel Analytics ELT Pipeline

An end-to-end ELT (Extract, Load, Transform) pipeline that processes 75,000 real hotel listings from Booking.com through Google Cloud Platform, producing analytics-ready tables in BigQuery.

## Architecture

```
Source (Hugging Face CSV)
        |
        v
[Extract + Clean] -- Python/pandas
        |
        v
[Stage] -- Google Cloud Storage
        |
        v
[Load] -- BigQuery (raw table)
        |
        v
[Transform] -- BigQuery SQL (analytics tables)
        |
        v
[Validate] -- Python quality checks
```

## Tech Stack

- **Language**: Python 3.10+
- **Cloud**: Google Cloud Platform (Cloud Storage, BigQuery)
- **Libraries**: google-cloud-bigquery, pandas, pyarrow
- **Data**: 75,000 Booking.com hotel listings (BrightData dataset)

## Pipeline Scripts

| Script | Purpose |
|--------|---------|
| `extract.py` | Downloads raw data, selects columns, cleans types, removes invalid rows |
| `load.py` | Uploads to GCS, creates BigQuery dataset, loads via `load_table_from_uri` |
| `transform.sql` | SQL transformations with CTEs, window functions (RANK, PERCENT_RANK, AVG OVER) |
| `run_transforms.py` | Executes SQL transformations against BigQuery |
| `validate.py` | Runs 5 data quality checks with PASS/FAIL reporting |

## SQL Transformations

The pipeline produces two analytics tables:

**market_summary** - City-level aggregations with:
- Average price, review score, star rating per city
- RANK() for city popularity within each country
- Price difference from country average using AVG() OVER

**pricing_analysis** - Listing-level metrics with:
- PERCENT_RANK() for price positioning within country
- RANK() for review ranking within city
- Discount percentage calculations
- City average comparisons using window functions

## How to Run

1. Install Google Cloud CLI and authenticate:
   ```bash
   gcloud init
   ```

2. Install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. Update `PROJECT_ID` and `BUCKET_NAME` in `load.py` and `run_transforms.py`

4. Run the pipeline:
   ```bash
   python extract.py
   python load.py
   python run_transforms.py
   python validate.py
   ```

## Data Quality Checks

The `validate.py` script verifies:
- Row count exceeds threshold (50,000+)
- No negative prices in raw data
- Review scores within valid range (0-10)
- Critical field null rates below 5%
- Transformed tables contain output rows

Exit code 1 on any failure (production-style behavior).