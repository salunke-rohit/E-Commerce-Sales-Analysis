
import pandas as pd
import numpy as np
from pathlib import Path


# ==========================================
# 1. FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "Ecommerce_Unclean_Project.xlsx"
OUTPUT_FILE = BASE_DIR / "Clean_Ecommerce.csv"


# ==========================================
# 2. LOAD DATA
# ==========================================

def load_data(file_path):
    print("\nLoading dataset...")

    df = pd.read_excel(file_path)

    print("Dataset loaded successfully!")
    print("Original Shape:", df.shape)

    return df


# ==========================================
# 3. CLEAN MISSING VALUES
# ==========================================

def clean_missing_values(df):

    print("\nCleaning missing values...")

    # Create a copy
    df = df.copy()

    # Remove extra spaces from text columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    # Replace invalid missing-value markers
    df.replace(
        ["N/A", "NULL", "null", "", " "],
        np.nan,
        inplace=True
    )

    # Fill missing phone numbers
    if "Phone" in df.columns:
        df["Phone"] = df["Phone"].fillna("Unknown")

    # Fill missing discount
    if "Discount" in df.columns:
        df["Discount"] = df["Discount"].fillna(0)

    return df


# ==========================================
# 4. REMOVE DUPLICATES
# ==========================================

def remove_duplicates(df):

    print("\nRemoving duplicates...")

    df = df.copy()

    original_rows = len(df)

    # Remove complete duplicate rows
    df = df.drop_duplicates()

    removed_rows = original_rows - len(df)

    print("Duplicate rows removed:", removed_rows)

    # Only use this if Order_ID must be unique
    # If one order can contain multiple products,
    # do not remove rows based on Order_ID.
    if "Order_ID" in df.columns:
        df = df.drop_duplicates(
            subset=["Order_ID"],
            keep="first"
        )

    return df


# ==========================================
# 5. STANDARDIZE TEXT
# ==========================================

def standardize_text(df):

    print("\nStandardizing text columns...")

    df = df.copy()

    text_columns = [
        "Customer_Name",
        "City",
        "State"
    ]

    for col in text_columns:

        if col in df.columns:
            df[col] = (
                df[col]
                .astype("string")
                .str.strip()
                .str.title()
            )

    return df


# ==========================================
# 6. CLEAN EMAIL
# ==========================================

def clean_emails(df):

    print("\nCleaning email addresses...")

    df = df.copy()

    if "Email" not in df.columns:
        return df

    df["Email"] = (
        df["Email"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    # Fix Gmail addresses missing @
    mask = (
        df["Email"].str.endswith("gmail.com", na=False)
        & ~df["Email"].str.contains("@", na=False)
    )

    df.loc[mask, "Email"] = (
        df.loc[mask, "Email"]
        .str.replace("gmail.com", "@gmail.com", regex=False)
    )

    # Validate email after correction
    df["Has_At"] = df["Email"].str.contains("@", na=False)

    return df


# ==========================================
# 7. CLEAN DATE COLUMNS
# ==========================================

def clean_dates(df):

    print("\nCleaning date columns...")

    df = df.copy()

    date_columns = [
        "Order_Date",
        "Delivery_Date"
    ]

    for col in date_columns:

        if col in df.columns:
            df[col] = pd.to_datetime(
                df[col],
                dayfirst=True,
                errors="coerce"
            )

    # Fill missing delivery date with order date
    if {"Delivery_Date", "Order_Date"}.issubset(df.columns):

        df["Delivery_Date"] = (
            df["Delivery_Date"]
            .fillna(df["Order_Date"])
        )

    return df


# ==========================================
# 8. CONVERT NUMERIC COLUMNS
# ==========================================

def convert_numeric(df):

    print("\nConverting numeric columns...")

    df = df.copy()

    numeric_columns = [
        "Qty",
        "Unit_Price",
        "Discount"
    ]

    for col in numeric_columns:

        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

    # Remove invalid quantities
    if "Qty" in df.columns:

        original_rows = len(df)

        df = df[df["Qty"] > 0].copy()

        removed = original_rows - len(df)

        print("Invalid quantity rows removed:", removed)

    return df


# ==========================================
# 9. FEATURE ENGINEERING
# ==========================================

def feature_engineering(df):

    print("\nCreating new columns...")

    df = df.copy()

    required_columns = [
        "Qty",
        "Unit_Price",
        "Discount",
        "Order_Date"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Gross sales
    df["sales"] = (
        df["Qty"] * df["Unit_Price"]
    )

    # Discount amount
    df["Discount_Amount"] = (
        df["sales"] * df["Discount"] / 100
    )

    # Net sales
    df["Net_Amount"] = (
        df["sales"] - df["Discount_Amount"]
    )

    # Assumed profit margin of 20%
    # Replace this with actual cost-based profit
    # when cost data is available.
    df["Profit"] = df["Net_Amount"] * 0.20

    # Date-based features
    df["Month"] = df["Order_Date"].dt.month_name()
    df["Year"] = df["Order_Date"].dt.year
    df["Weekday"] = df["Order_Date"].dt.day_name()

    return df


# ==========================================
# 10. SAVE CLEANED DATA
# ==========================================

def save_data(df, output_file):

    print("\nExporting cleaned dataset...")

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        output_file,
        index=False
    )

    print("File saved successfully!")
    print("Location:", output_file)


# ==========================================
# 11. MAIN FUNCTION
# ==========================================

def main():

    print("=" * 45)
    print(" E-COMMERCE DATA CLEANING AUTOMATION ")
    print("=" * 45)

    # Load
    df = load_data(INPUT_FILE)

    initial_rows = len(df)

    # Cleaning pipeline
    df = clean_missing_values(df)
    df = remove_duplicates(df)
    df = standardize_text(df)
    df = clean_emails(df)
    df = clean_dates(df)
    df = convert_numeric(df)

    # Feature engineering
    df = feature_engineering(df)

    # Export
    save_data(df, OUTPUT_FILE)

    # Final report
    print("\n" + "=" * 45)
    print(" DATA CLEANING REPORT ")
    print("=" * 45)

    print("Initial Rows:", initial_rows)
    print("Final Rows:", len(df))
    print("Rows Removed:", initial_rows - len(df))
    print("Final Columns:", len(df.columns))
    print("Final Shape:", df.shape)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nData cleaning completed successfully!")


# ==========================================
# 12. SCRIPT ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
