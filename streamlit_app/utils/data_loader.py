"""
Data loading utilities — cached so the CSV is only read once per session,
not on every widget interaction (Streamlit reruns the whole script on
every interaction, so caching here matters a lot for responsiveness).
"""

import os
import pandas as pd
import streamlit as st

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


@st.cache_data
def load_posts() -> pd.DataFrame:
    df = pd.read_csv(os.path.join(DATA_DIR, "featured_reddit_posts.csv"),
                      parse_dates=["created_utc", "posting_date"])
    df["year_week"] = df["created_utc"].dt.strftime("%Y-W%W")
    return df


@st.cache_data
def load_keywords() -> pd.DataFrame:
    return pd.read_csv(os.path.join(DATA_DIR, "top_keywords_high_performing.csv"))


def apply_filters(df: pd.DataFrame, subreddits, topics, date_range, day_periods) -> pd.DataFrame:
    """Applies the shared sidebar filters. Called at the top of every page."""
    filtered = df.copy()

    if subreddits:
        filtered = filtered[filtered["subreddit"].isin(subreddits)]
    if topics:
        filtered = filtered[filtered["topic_category"].isin(topics)]
    if day_periods:
        filtered = filtered[filtered["day_period"].isin(day_periods)]
    if date_range and len(date_range) == 2:
        start, end = date_range
        filtered = filtered[
            (filtered["posting_date"] >= pd.Timestamp(start)) &
            (filtered["posting_date"] <= pd.Timestamp(end))
        ]

    return filtered


def format_number(n) -> str:
    """1234567 -> '1.23M', 4500 -> '4.5K'"""
    n = float(n)
    if abs(n) >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if abs(n) >= 1_000:
        return f"{n / 1_000:.1f}K"
    return f"{n:,.0f}"
