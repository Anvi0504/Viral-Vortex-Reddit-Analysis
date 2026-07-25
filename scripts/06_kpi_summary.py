"""
Viral Vortex - Business KPI Summary
=======================================
Calculates the core business KPIs and exports them as JSON (for the
dashboard) and CSV (for reporting / Power BI import).

Run: python 06_kpi_summary.py
"""

import json
import pandas as pd

FEATURED_PATH = "../data/featured_reddit_posts.csv"
OUT_JSON = "../outputs/kpi_summary.json"
OUT_CSV = "../outputs/kpi_summary.csv"


def main():
    print("Viral Vortex — KPI Summary")
    df = pd.read_csv(FEATURED_PATH, parse_dates=["created_utc"])

    kpis = {}

    # --- headline KPIs ---
    kpis["total_posts"] = int(len(df))
    kpis["total_upvotes"] = int(df["upvotes"].sum())
    kpis["avg_upvotes"] = round(df["upvotes"].mean(), 1)
    kpis["avg_comments"] = round(df["num_comments"].mean(), 1)
    kpis["avg_upvote_ratio"] = round(df["upvote_ratio"].mean(), 3)
    kpis["communities_covered"] = int(df["subreddit"].nunique())
    kpis["unique_creators"] = int(df["author"].nunique())
    kpis["ai_related_pct"] = round(100 * df["is_ai_related"].mean(), 1)
    kpis["date_range"] = {
        "start": df["created_utc"].min().strftime("%Y-%m-%d"),
        "end": df["created_utc"].max().strftime("%Y-%m-%d"),
    }

    # --- most popular topics ---
    topic_stats = (
        df.groupby("topic_category")
        .agg(post_count=("post_id", "count"),
             avg_engagement=("engagement_score", "mean"),
             total_upvotes=("upvotes", "sum"))
        .sort_values("avg_engagement", ascending=False)
        .round(1)
        .reset_index()
    )
    kpis["top_topics"] = topic_stats.to_dict(orient="records")

    # --- best posting time ---
    hour_stats = (
        df.groupby("posting_hour")["engagement_score"]
        .mean().round(1).sort_values(ascending=False)
        .reset_index().rename(columns={"engagement_score": "avg_engagement"})
    )
    kpis["best_hours"] = hour_stats.head(5).to_dict(orient="records")
    kpis["hourly_engagement"] = hour_stats.sort_values("posting_hour").to_dict(orient="records") \
        if "posting_hour" in hour_stats else hour_stats.to_dict(orient="records")
    # keep full 24h curve sorted by hour for charting
    full_hours = (df.groupby("posting_hour")["engagement_score"].mean().round(1)
                  .reindex(range(24)).reset_index()
                  .rename(columns={"engagement_score": "avg_engagement"}))
    kpis["hourly_engagement"] = full_hours.to_dict(orient="records")

    day_period_stats = (
        df.groupby("day_period")["engagement_score"].mean().round(1)
        .sort_values(ascending=False).reset_index()
        .rename(columns={"engagement_score": "avg_engagement"})
    )
    kpis["day_period_ranking"] = day_period_stats.to_dict(orient="records")

    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_stats = (df.groupby("posting_day_of_week")["engagement_score"].mean()
                 .round(1).reindex(dow_order).reset_index()
                 .rename(columns={"engagement_score": "avg_engagement"}))
    kpis["day_of_week_ranking"] = dow_stats.to_dict(orient="records")

    # --- top communities ---
    sub_stats = (
        df.groupby("subreddit")
        .agg(post_count=("post_id", "count"),
             avg_engagement=("engagement_score", "mean"),
             avg_upvotes=("upvotes", "mean"),
             avg_comments=("num_comments", "mean"))
        .sort_values("avg_engagement", ascending=False)
        .round(1).reset_index()
    )
    kpis["top_communities"] = sub_stats.to_dict(orient="records")

    # --- top creators (min 3 posts) ---
    author_stats = (
        df[df["author"] != "[deleted]"]
        .groupby("author")
        .agg(post_count=("post_id", "count"),
             avg_engagement=("engagement_score", "mean"),
             total_upvotes=("upvotes", "sum"))
    )
    author_stats = author_stats[author_stats["post_count"] >= 3]
    author_stats = author_stats.sort_values("avg_engagement", ascending=False).round(1).reset_index()
    kpis["top_creators"] = author_stats.head(15).to_dict(orient="records")

    # --- top posts ---
    top_posts = df.sort_values("engagement_score", ascending=False).head(20)[
        ["title", "subreddit", "author", "upvotes", "num_comments", "engagement_score", "created_utc"]
    ].copy()
    top_posts["created_utc"] = top_posts["created_utc"].astype(str)
    kpis["top_posts"] = top_posts.to_dict(orient="records")

    # --- weekly trend ---
    df["year_week"] = df["created_utc"].dt.strftime("%Y-W%W")
    weekly = (df.groupby("year_week")
              .agg(post_count=("post_id", "count"),
                   total_upvotes=("upvotes", "sum"),
                   avg_engagement=("engagement_score", "mean"),
                   ai_share_pct=("is_ai_related", lambda x: round(100 * x.mean(), 1)))
              .round(1).reset_index())
    kpis["weekly_trend"] = weekly.to_dict(orient="records")

    # --- content type comparison ---
    content_stats = (df.groupby("content_type")["engagement_score"].mean().round(1)
                      .reset_index().rename(columns={"engagement_score": "avg_engagement"}))
    kpis["content_type_comparison"] = content_stats.to_dict(orient="records")

    # --- title length buckets ---
    def bucket(n):
        if n <= 6:
            return "Short (<=6 words)"
        elif n <= 12:
            return "Medium (7-12 words)"
        return "Long (13+ words)"
    df["title_bucket"] = df["title_word_count"].apply(bucket)
    title_stats = (df.groupby("title_bucket")["engagement_score"].mean().round(1)
                    .reindex(["Short (<=6 words)", "Medium (7-12 words)", "Long (13+ words)"])
                    .reset_index().rename(columns={"engagement_score": "avg_engagement"}))
    kpis["title_length_comparison"] = title_stats.to_dict(orient="records")

    # --- virality tier distribution ---
    tier_dist = df["virality_tier"].value_counts().reset_index()
    tier_dist.columns = ["virality_tier", "count"]
    kpis["virality_distribution"] = tier_dist.to_dict(orient="records")

    # save
    with open(OUT_JSON, "w") as f:
        json.dump(kpis, f, indent=2, default=str)

    # flat CSV for headline KPIs (Power BI / reporting friendly)
    flat = {k: v for k, v in kpis.items() if isinstance(v, (int, float, str))}
    pd.DataFrame([flat]).to_csv(OUT_CSV, index=False)

    print(f"Saved KPI summary to {OUT_JSON} and {OUT_CSV}")
    print("\nHeadline KPIs:")
    for k, v in flat.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
