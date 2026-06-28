from google.cloud import bigquery

PROJECT_ID = "project-d5366bee-0667-4a71-848"
DATASET_ID = "hotel_analytics"


def run_transforms():
    client = bigquery.Client(project=PROJECT_ID)

    with open("transform.sql", "r") as f:
        sql_content = f.read()

    statements = [s.strip() for s in sql_content.split(";") if s.strip()]

    for i, statement in enumerate(statements, 1):
        print(f"Running transformation {i}/{len(statements)}...")
        query_job = client.query(statement)
        query_job.result()
        print(f"  Completed successfully")

    print("\nVerifying results:")
    for table_name in ["market_summary", "pricing_analysis"]:
        table = client.get_table(f"{PROJECT_ID}.{DATASET_ID}.{table_name}")
        print(f"  {table_name}: {table.num_rows} rows")

    print("\nSample query - Top 5 most expensive cities:")
    sample_query = f"""
        SELECT city, listing_country, avg_price, total_listings
        FROM `{DATASET_ID}.market_summary`
        ORDER BY avg_price DESC
        LIMIT 5
    """
    results = client.query(sample_query).result()
    for row in results:
        print(f"  {row.city}, {row.listing_country}: ${row.avg_price} ({row.total_listings} listings)")


if __name__ == "__main__":
    run_transforms()