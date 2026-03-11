"""
Script 3: Clean Dataset
========================================================================
Reads the raw JSON files from Part 1 (bestsellers.json) and Part 2 
(book_details.json), merges them, cleans the formatting, casts data types, 
and exports the final 10-column dataset.

Output: 
  - data/processed/bestsellers_part1.csv
  - data/final/romantasy_books_dataset.csv
"""

import json
import os
import re
from datetime import datetime
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
RAW_DIR = os.path.join(PROJECT_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(PROJECT_DIR, "data", "processed")
FINAL_DIR = os.path.join(PROJECT_DIR, "data", "final")

P1_FILE = os.path.join(RAW_DIR, "bestsellers.json")
P2_FILE = os.path.join(RAW_DIR, "book_details.json")


def clean_publication_date(raw: str) -> str | None:
    if not isinstance(raw, str) or not raw.strip(): return None
    raw = raw.strip()
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%B %d %Y", "%d %B %Y", "%Y-%m-%d"):
        try: return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError: continue
    return raw


def main():
    print("=" * 65)
    print(" Script 3: Clean Dataset (Part 3)")
    print("=" * 65)

    if not os.path.exists(P1_FILE) or not os.path.exists(P2_FILE):
        print("ERROR: Missing raw JSON files. Run Script 1 and Script 2 first.")
        return

    with open(P1_FILE, "r", encoding="utf-8") as f:
        books_p1 = json.load(f)
    with open(P2_FILE, "r", encoding="utf-8") as f:
        books_p2 = json.load(f)

    # Convert lists to dictionaries keyed by URL for easy merging
    dict_p1 = {b["url"]: b for b in books_p1 if b.get("url")}
    dict_p2 = {b["url"]: b for b in books_p2 if b.get("url")}

    merged_data = []
    for url, p1_data in dict_p1.items():
        p2_data = dict_p2.get(url, {})
        
        # Clean Date
        raw_date = p2_data.get("publication_date")
        clean_date = clean_publication_date(raw_date)

        merged_data.append({
            "Rank": p1_data.get("rank"),
            "Title": p1_data.get("title"),
            "Author": p1_data.get("author"),
            "Rating": p1_data.get("rating"),
            "Reviews": p1_data.get("reviews"),
            "Price": p1_data.get("price"),
            "URL": url,
            "Description": p2_data.get("description"),
            "Publisher": p2_data.get("publisher"),
            "Publication Date": clean_date,
        })

    df = pd.DataFrame(merged_data)

    # Clean Reviews column: remove commas and non-digits, convert to numeric
    if "Reviews" in df.columns:
        df["Reviews"] = df["Reviews"].astype(str).str.replace(r"[^\d]", "", regex=True)
        df["Reviews"] = pd.to_numeric(df["Reviews"], errors="coerce")
        df["Reviews"] = df["Reviews"].astype(pd.Int32Dtype())
    
    # Clean Price column: remove currency symbols and convert to float
    if "Price" in df.columns:
        df["Price"] = df["Price"].astype(str).str.replace(r"[^\d\.]", "", regex=True)
        df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
        
    # Clean Rating column: extract first number
    if "Rating" in df.columns:
        df["Rating"] = df["Rating"].astype(str).str.extract(r"(\d+\.?\d*)")[0]
        df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
        
    # Clean Rank column
    if "Rank" in df.columns:
        df["Rank"] = df["Rank"].astype(str).str.replace(r"[^\d]", "", regex=True)
        df["Rank"] = pd.to_numeric(df["Rank"], errors="coerce").astype(pd.Int32Dtype())

    # Export Part 1 CSV (7 columns)
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    p1_cols = ["Rank", "Title", "Author", "Rating", "Reviews", "Price", "URL"]
    df_p1 = df[p1_cols]
    out_p1 = os.path.join(PROCESSED_DIR, "bestsellers_part1.csv")
    df_p1.to_csv(out_p1, index=False)
    print(f"Saved Part 1 CSV → {out_p1}")

    # Export Final Dataset (10 columns)
    os.makedirs(FINAL_DIR, exist_ok=True)
    out_final = os.path.join(FINAL_DIR, "romantasy_books_dataset.csv")
    df.to_csv(out_final, index=False)
    print(f"Saved Final Dataset → {out_final}")

    print("\n── Final Dataset Stats ──")
    print(f"Total Rows: {len(df)}")
    print(f"Columns: {df.columns.tolist()}")
    print("\nDone ✓")


if __name__ == "__main__":
    main()
