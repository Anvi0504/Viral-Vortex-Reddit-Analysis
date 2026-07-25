"""
Viral Vortex - Feature Engineering
=====================================
Builds new columns on top of the cleaned dataset to support KPI
calculation, EDA, and the dashboard.

New features:
  - posting_hour, posting_day_of_week, is_weekend, day_period
  - title_length, title_word_count, has_question_mark, has_number
  - engagement_score        (weighted combination of upvotes & comments)
  - comments_per_upvote     (discussion intensity)
  - virality_tier           (Low / Medium / High / Viral, by engagement percentile)
  - topic_category          (rule-based topic tagging from title keywords)
  - is_ai_related           (flag for AI/tech keyword presence)
  - content_type            (Self post / Link post)

Run: python 04_feature_engineering.py
"""

import re
import numpy as np
import pandas as pd

CLEAN_PATH = "../data/cleaned_reddit_posts.csv"
FEATURED_PATH = "../data/featured_reddit_posts.csv"

AI_KEYWORDS = ["ai", "chatgpt", "gpt", "machine learning", "neural network",
               "llm", "openai", "claude", "artificial intelligence", "robot",
               "automation", "deep learning"]

TOPIC_RULES = {
    "AI & Machine Learning": AI_KEYWORDS,
    "Finance & Markets": ["market", "stock", "invest", "earnings", "crypto",
                           "bitcoin", "portfolio", "fund", "trading"],
    "Policy & Regulation": ["regulation", "policy", "election", "ban", "law",
                             "government"],
    "Corporate & Business": ["startup", "merger", "layoffs", "ipo", "ceo",
                              "acquisition"],
    "Hardware & Devices": ["chip", "device", "gadget", "app", "smartphone",
                            "hardware"],
    "Security": ["security", "breach", "hack", "privacy", "leaked"],
}


def tag_topic(title: str) -> str:
    t = title.lower()
    for topic, keywords in TOPIC_RULES.items():
        if any(kw in t for kw in keywords):
            return topic
    return "General / Other"


def day_period(hour: int) -> str:
    if 5 <= hour < 12:
        return "Morning (5-11)"
    elif 12 <= hour < 17:
        return "Afternoon (12-16)"
    elif 17 <= hour < 22:
        return "Evening (17-21)"
    else:
        return "Night (22-4)"


def main():
    print("Viral Vortex — Feature Engineering")
    df = pd.read_csv(CLEAN_PATH, parse_dates=["created_utc"])

    # --- time-based features ---
    df["posting_hour"] = df["created_utc"].dt.hour
    df["posting_day_of_week"] = df["created_utc"].dt.day_name()
    df["posting_date"] = df["created_utc"].dt.date
    df["is_weekend"] = df["created_utc"].dt.dayofweek >= 5
    df["day_period"] = df["posting_hour"].apply(day_period)

    # --- title-based features ---
    df["title_length"] = df["title"].str.len()
    df["title_word_count"] = df["title"].str.split().str.len()
    df["has_question_mark"] = df["title"].str.contains(r"\?", regex=True)
    df["has_number"] = df["title"].str.contains(r"\d", regex=True)

    # --- topic tagging ---
    df["topic_category"] = df["title"].apply(tag_topic)
    df["is_ai_related"] = df["topic_category"] == "AI & Machine Learning"

    # --- content type ---
    df["content_type"] = np.where(df["is_self"], "Self post", "Link post")

    # --- engagement metrics ---
    # weighted score: upvotes matter most, comments signal deeper engagement
    df["engagement_score"] = (df["upvotes"] * 1.0 + df["num_comments"] * 4.0).round(1)
    df["comments_per_upvote"] = (df["num_comments"] / df["upvotes"].replace(0, np.nan)).fillna(0).round(4)

    # --- virality tier by engagement_score percentile ---
    quantiles = df["engagement_score"].quantile([0.5, 0.8, 0.95]).values

    def tier(score):
        if score >= quantiles[2]:
            return "Viral (top 5%)"
        elif score >= quantiles[1]:
            return "High (top 20%)"
        elif score >= quantiles[0]:
            return "Medium (top 50%)"
        else:
            return "Low"

    df["virality_tier"] = df["engagement_score"].apply(tier)

    df.to_csv(FEATURED_PATH, index=False)
    print(f"Saved {len(df)} rows with {len(df.columns)} columns to {FEATURED_PATH}")
    print("\nNew columns added:")
    new_cols = ["posting_hour", "posting_day_of_week", "posting_date", "is_weekend",
                "day_period", "title_length", "title_word_count", "has_question_mark",
                "has_number", "topic_category", "is_ai_related", "content_type",
                "engagement_score", "comments_per_upvote", "virality_tier"]
    print(", ".join(new_cols))


if __name__ == "__main__":
    main()
