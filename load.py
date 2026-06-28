import subprocess
import sys
from google.cloud import bigquery

PROJECT_ID = "project-d5366bee-0667-4a71-848"
DATASET_ID = "hotel_analytics"
TABLE_ID = "raw_listings"
BUCKET_NAME = "gp-hotel-pipeline-2806"
LOCAL_FILE = "data/hotel_listings_clean.csv"
GCS_URI = f"gs://{BUCKET_NAME}/hotel_listings_clean.csv"


def upload_to_gcs():
    print(f"Uploading {LOCAL_FILE} to {GCS_URI}...")
    result = subprocess.run(
        ["gsutil", "cp", LOCAL_FILE, GCS_URI],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Upload failed: {result.stderr}")
        sys.exit(1)
    print("Upload complete")


def create_dataset():
    client = bigquery.Client(project=PROJECT_ID)
    dataset_ref = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset_ref.location = "US"
    client.create_dataset(dataset_ref, exists_ok=True)
    print(f"Dataset {DATASET_ID} ready")


def load_to_bigquery():
    client = bigquery.Client(project=PROJECT_ID)
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        autodetect=True,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )

    print(f"Loading data from {GCS_URI} into {table_ref}...")
    load_job = client.load_table_from_uri(GCS_URI, table_ref, job_config=job_config)
    load_job.result()

    table = client.get_table(table_ref)
    print(f"Loaded {table.num_rows} rows into {table_ref}")


if __name__ == "__main__":
    upload_to_gcs()
    create_dataset()
    load_to_bigquery()