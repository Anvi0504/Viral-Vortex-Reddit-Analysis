"""
Viral Vortex - Data Cleaning & Preprocessing
===============================================
Reads the raw Reddit dataset and produces a cleaned, analysis-ready CSV.

Cleaning steps:
  1. Drop exact duplicate posts (by post_id)
  2. Handle missing values (author, num_comments, upvote_ratio)
  3. Strip whitespace from text fields
  4. Fix invalid numeric values (negative upvotes/comments)
  5. Parse timestamps into proper datetime
  6. Enforce correct dtypes
  7. Remove NSFW posts (over_18) - out of scope for this business use case
  8. Drop posts with empty/very short titles

Run: python 03_data_cleaning.py
"""

import pandas as pd
import numpy as np

RAW_PATH = "../data/raw_reddit_posts.csv"
CLEAN_PATH = "../data/cleaned_reddit_posts.csv"


def main():
    print("Viral Vortex — Data Cleaning")
    df = pd.read_csv(RAW_PATH)
    n_start = len(df)
    print(f"Loaded {n_start} raw rows")

    # 1. Drop exact duplicates by post_id
    df = df.drop_duplicates(subset="post_id", keep="first")
    print(f"After dedup: {len(df)} rows (-{n_start - len(df)})")

    # 2. Strip whitespace on text columns
    text_cols = ["title", "author", "subreddit", "flair", "selftext"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({"nan": np.nan, "": np.nan})

    # 3. Handle missing values
    df["author"] = df["author"].fillna("[deleted]")
    df["flair"] = df["flair"].fillna("None")
    df["selftext"] = df["selftext"].fillna("")

    df["num_comments"] = pd.to_numeric(df["num_comments"], errors="coerce")
    df["num_comments"] = df["num_comments"].fillna(df["num_comments"].median())

    df["upvote_ratio"] = pd.to_numeric(df["upvote_ratio"], errors="coerce")
    df["upvote_ratio"] = df["upvote_ratio"].fillna(df["upvote_ratio"].median())

    # 4. Fix invalid numeric values
    df["upvotes"] = pd.to_numeric(df["upvotes"], errors="coerce")
    df = df[df["upvotes"].notna()]
    df.loc[df["upvotes"] < 0, "upvotes"] = np.nan
    df["upvotes"] = df["upvotes"].fillna(df["upvotes"].median())
    df["upvotes"] = df["upvotes"].astype(int)

    df.loc[df["num_comments"] < 0, "num_comments"] = 0
    df["num_comments"] = df["num_comments"].astype(int)

    df["upvote_ratio"] = df["upvote_ratio"].clip(0, 1)

    # 5. Parse timestamps
    df["created_utc"] = pd.to_datetime(df["created_utc"], errors="coerce", utc=True)
    df = df[df["created_utc"].notna()]

    # 6. Drop rows with missing/too-short titles
    df = df[df["title"].notna()]
    df = df[df["title"].str.len() >= 5]

    # 7. Remove NSFW posts (out of scope for this business use case)
    df["over_18"] = df["over_18"].astype(str).str.lower().isin(["true", "1"])
    df = df[~df["over_18"]]

    # 8. Enforce dtypes
    df["is_self"] = df["is_self"].astype(str).str.lower().isin(["true", "1"])
    df["subreddit"] = df["subreddit"].astype(str)

    # Reset index
    df = df.reset_index(drop=True)

    print(f"Final cleaned dataset: {len(df)} rows "
          f"({n_start - len(df)} removed, {(n_start - len(df)) / n_start:.1%})")

    df.to_csv(CLEAN_PATH, index=False)
    print(f"Saved to {CLEAN_PATH}")

    # quick data quality summary
    print("\nMissing values remaining per column:")
    print(df.isna().sum()[df.isna().sum() > 0])


if __name__ == "__main__":
    main()
