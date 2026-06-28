import pandas as pd
import os

# URL pointing to the BrightData Booking.com hotel listings dataset on Hugging Face
DATASET_URL = "https://huggingface.co/datasets/BrightData/Booking.com-Listings/resolve/main/booking-listings.csv"
OUTPUT_DIR = "data"
OUTPUT_FILE = "hotel_listings_clean.csv"


def extract_and_clean():
    print("Downloading hotel listings dataset from Hugging Face...")
    df = pd.read_csv(DATASET_URL)
    print(f"Downloaded {len(df)} records with {len(df.columns)} columns")

    # Keep only the columns relevant to hotel analytics
    columns_to_keep = [
        "id",
        "title",
        "city",
        "location",
        "full_location",
        "star_rating",
        "review_score",
        "review_count",
        "final_price",
        "original_price",
        "currency",
        "free_cancellation_until",
        "hotel_rank",
        "nb_bedrooms",
        "nb_all_beds",
        "listing_country",
        "check_in",
        "check_out",
        "adults",
        "rooms",
    ]

    df_clean = df[columns_to_keep].copy()
        # Convert columns that should be numeric but may contain string values
    df_clean["star_rating"] = pd.to_numeric(df_clean["star_rating"], errors="coerce")
    df_clean["review_score"] = pd.to_numeric(df_clean["review_score"], errors="coerce")
    df_clean["review_count"] = pd.to_numeric(df_clean["review_count"], errors="coerce")
    df_clean["final_price"] = pd.to_numeric(df_clean["final_price"], errors="coerce")
    df_clean["original_price"] = pd.to_numeric(
        df_clean["original_price"], errors="coerce"
    )
    df_clean["hotel_rank"] = pd.to_numeric(df_clean["hotel_rank"], errors="coerce")
    df_clean["nb_bedrooms"] = pd.to_numeric(df_clean["nb_bedrooms"], errors="coerce")
    df_clean["nb_all_beds"] = pd.to_numeric(df_clean["nb_all_beds"], errors="coerce")
    df_clean["adults"] = pd.to_numeric(df_clean["adults"], errors="coerce")
    df_clean["rooms"] = pd.to_numeric(df_clean["rooms"], errors="coerce")

    # Drop rows where price is missing (critical for analysis)
    initial_count = len(df_clean)
    df_clean = df_clean.dropna(subset=["final_price"])
    dropped = initial_count - len(df_clean)
    print(f"Dropped {dropped} rows with missing price")

    # Save the cleaned data to a CSV file
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
    df_clean.to_csv(output_path, index=False)
    print(f"Saved {len(df_clean)} cleaned records to {output_path}")

    # Print a summary of data quality for key fields
    print("\nExtraction Summary:")
    print(f"  Columns: {len(df_clean.columns)}")
    print(f"  Rows: {len(df_clean)}")
    print(f"  Null rates:")
    for col in ["star_rating", "review_score", "original_price"]:
        null_pct = round(df_clean[col].isna().mean() * 100, 1)
        print(f"    {col}: {null_pct}%")

    return output_path


if __name__ == "__main__":
    extract_and_clean()