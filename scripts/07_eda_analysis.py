"""
Viral Vortex - Exploratory Data Analysis
============================================
Generates the core EDA charts as PNG files and a keyword-frequency
analysis of high-performing post titles.

Run: python 07_eda_analysis.py
"""

import re
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

FEATURED_PATH = "../data/featured_reddit_posts.csv"
OUT_DIR = "../outputs/charts"

sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 130

STOPWORDS = set("""a an the is are was were be been being to of in on for with and or
but if this that these those it its as at by from your you i we our us just how why
what who which not no new best top vs how's don't can can't will would should""".split())


def keyword_frequency(df, top_n=25):
    high_perf = df[df["virality_tier"].isin(["Viral (top 5%)", "High (top 20%)"])]
    words = Counter()
    for title in high_perf["title"]:
        tokens = re.findall(r"[a-zA-Z']+", str(title).lower())
        for t in tokens:
            if t not in STOPWORDS and len(t) > 2:
                words[t] += 1
    return words.most_common(top_n)


def main():
    print("Viral Vortex — EDA Analysis")
    df = pd.read_csv(FEATURED_PATH, parse_dates=["created_utc"])
    import os
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Engagement by hour of day
    plt.figure(figsize=(10, 5))
    hourly = df.groupby("posting_hour")["engagement_score"].mean()
    sns.barplot(x=hourly.index, y=hourly.values, color="#4C72B0")
    plt.title("Average Engagement Score by Posting Hour (UTC)")
    plt.xlabel("Hour of Day")
    plt.ylabel("Avg Engagement Score")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/engagement_by_hour.png")
    plt.close()

    # 2. Top subreddits by engagement
    plt.figure(figsize=(10, 6))
    sub_stats = df.groupby("subreddit")["engagement_score"].mean().sort_values(ascending=True)
    sub_stats.plot(kind="barh", color="#55A868")
    plt.title("Average Engagement Score by Subreddit")
    plt.xlabel("Avg Engagement Score")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/engagement_by_subreddit.png")
    plt.close()

    # 3. Topic category distribution & performance
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    topic_counts = df["topic_category"].value_counts()
    axes[0].pie(topic_counts.values, labels=topic_counts.index, autopct="%1.0f%%", startangle=90)
    axes[0].set_title("Post Volume by Topic Category")

    topic_engage = df.groupby("topic_category")["engagement_score"].mean().sort_values(ascending=False)
    sns.barplot(x=topic_engage.values, y=topic_engage.index, ax=axes[1], color="#C44E52")
    axes[1].set_title("Avg Engagement by Topic Category")
    axes[1].set_xlabel("Avg Engagement Score")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/topic_analysis.png")
    plt.close()

    # 4. Engagement distribution (log scale) + virality tiers
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.histplot(df["engagement_score"], bins=60, log_scale=(True, False), ax=axes[0], color="#8172B2")
    axes[0].set_title("Distribution of Engagement Scores (log scale)")
    axes[0].set_xlabel("Engagement Score")

    tier_order = ["Low", "Medium (top 50%)", "High (top 20%)", "Viral (top 5%)"]
    tier_counts = df["virality_tier"].value_counts().reindex(tier_order)
    sns.barplot(x=tier_counts.index, y=tier_counts.values, ax=axes[1], color="#CCB974")
    axes[1].set_title("Post Count by Virality Tier")
    axes[1].tick_params(axis="x", rotation=20)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/engagement_distribution.png")
    plt.close()

    # 5. Weekly trend: total posts & AI share
    plt.figure(figsize=(12, 5))
    df["year_week"] = df["created_utc"].dt.strftime("%Y-W%W")
    weekly = df.groupby("year_week").agg(
        avg_engagement=("engagement_score", "mean"),
        ai_share=("is_ai_related", "mean")
    ).reset_index()
    weekly = weekly.sort_values("year_week")
    fig, ax1 = plt.subplots(figsize=(12, 5))
    ax1.plot(weekly["year_week"], weekly["avg_engagement"], color="#4C72B0", marker="o", label="Avg Engagement")
    ax1.set_ylabel("Avg Engagement Score", color="#4C72B0")
    ax1.tick_params(axis="x", rotation=75)
    ax2 = ax1.twinx()
    ax2.plot(weekly["year_week"], weekly["ai_share"] * 100, color="#C44E52", marker="s", label="AI Post Share %")
    ax2.set_ylabel("AI-Related Post Share (%)", color="#C44E52")
    plt.title("Weekly Engagement Trend & AI Topic Growth")
    fig.tight_layout()
    plt.savefig(f"{OUT_DIR}/weekly_trend.png")
    plt.close()

    # 6. Day of week performance
    plt.figure(figsize=(9, 5))
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_stats = df.groupby("posting_day_of_week")["engagement_score"].mean().reindex(dow_order)
    sns.barplot(x=dow_stats.index, y=dow_stats.values, color="#64B5CD")
    plt.title("Average Engagement Score by Day of Week")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/engagement_by_dayofweek.png")
    plt.close()

    print(f"Saved 6 charts to {OUT_DIR}/")

    # --- keyword analysis ---
    top_keywords = keyword_frequency(df)
    kw_df = pd.DataFrame(top_keywords, columns=["keyword", "frequency"])
    kw_df.to_csv("../outputs/top_keywords_high_performing.csv", index=False)

    plt.figure(figsize=(9, 8))
    sns.barplot(x="frequency", y="keyword", data=kw_df, color="#DD8452")
    plt.title("Top Keywords in High-Performing Post Titles (Top 20%+ engagement)")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/top_keywords.png")
    plt.close()

    print("Saved keyword analysis to ../outputs/top_keywords_high_performing.csv")
    print("\nTop 10 keywords in high-performing posts:")
    for kw, freq in top_keywords[:10]:
        print(f"  {kw}: {freq}")

    # --- correlation summary (printed, for README/report) ---
    print("\nCorrelation of numeric features with engagement_score:")
    corr_cols = ["title_length", "title_word_count", "upvote_ratio", "posting_hour"]
    print(df[corr_cols + ["engagement_score"]].corr()["engagement_score"].drop("engagement_score").round(3))


if __name__ == "__main__":
    main()
