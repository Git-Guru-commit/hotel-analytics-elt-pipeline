import sys
from google.cloud import bigquery

PROJECT_ID = "project-d5366bee-0667-4a71-848"
DATASET_ID = "hotel_analytics"


def run_quality_checks():
    client = bigquery.Client(project=PROJECT_ID)
    checks = []

    query = f"SELECT COUNT(*) as cnt FROM `{DATASET_ID}.raw_listings`"
    result = list(client.query(query).result())[0]
    row_count = result.cnt
    passed = row_count > 50000
    checks.append(("Row count > 50,000", passed, f"Actual: {row_count}"))

    query = f"""
        SELECT COUNT(*) as cnt
        FROM `{DATASET_ID}.raw_listings`
        WHERE final_price < 0
    """
    result = list(client.query(query).result())[0]
    passed = result.cnt == 0
    checks.append(("No negative prices", passed, f"Violations: {result.cnt}"))

    query = f"""
        SELECT COUNT(*) as cnt
        FROM `{DATASET_ID}.raw_listings`
        WHERE review_score < 0 OR review_score > 10
    """
    result = list(client.query(query).result())[0]
    passed = result.cnt == 0
    checks.append(("Review scores in range 0-10", passed, f"Violations: {result.cnt}"))

    query = f"""
        SELECT
            ROUND(COUNTIF(id IS NULL) / COUNT(*) * 100, 2) as id_null_pct,
            ROUND(COUNTIF(final_price IS NULL) / COUNT(*) * 100, 2) as price_null_pct,
            ROUND(COUNTIF(city IS NULL) / COUNT(*) * 100, 2) as city_null_pct
        FROM `{DATASET_ID}.raw_listings`
    """
    result = list(client.query(query).result())[0]
    max_null = max(result.id_null_pct, result.price_null_pct, result.city_null_pct)
    passed = max_null < 5
    checks.append((
        "Critical field null rate < 5%",
        passed,
        f"id: {result.id_null_pct}%, price: {result.price_null_pct}%, city: {result.city_null_pct}%",
    ))

    for table_name in ["market_summary", "pricing_analysis"]:
        table = client.get_table(f"{PROJECT_ID}.{DATASET_ID}.{table_name}")
        passed = table.num_rows > 0
        checks.append((f"Table {table_name} has rows", passed, f"Rows: {table.num_rows}"))

    print("\n" + "=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)
    all_passed = True
    for check_name, passed, detail in checks:
        status = "PASS" if passed else "FAIL"
        marker = "[+]" if passed else "[X]"
        print(f"  {marker} {status}: {check_name} ({detail})")
        if not passed:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("All checks passed! Pipeline output is valid.")
    else:
        print("FAILED - Investigate before promoting to production.")
    print("=" * 60)

    if not all_passed:
        sys.exit(1)


if __name__ == "__main__":
    run_quality_checks()