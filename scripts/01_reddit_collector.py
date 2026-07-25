"""
Viral Vortex - Reddit Data Collector
======================================
Collects post-level data from Reddit using PRAW (Python Reddit API Wrapper).

SETUP:
1. Create a Reddit app at https://www.reddit.com/prefs/apps (type: "script")
2. Set environment variables (or fill in a .env file):
     REDDIT_CLIENT_ID
     REDDIT_CLIENT_SECRET
     REDDIT_USER_AGENT   e.g. "viral-vortex/1.0 by u/yourusername"
3. Run: python 01_reddit_collector.py

If credentials are not found, the script prints instructions and exits —
it will NOT silently fall back to fake data, so you always know which
mode you're in. For learning/demo purposes without API access, use
02_synthetic_data_generator.py instead, which produces a realistic
dataset with the exact same schema so the rest of the pipeline
(cleaning, features, SQL, KPIs, dashboard) works identically either way.
"""

import os
import csv
import sys
import time
from datetime import datetime, timezone

SUBREDDITS = [
    "technology", "MachineLearning", "artificial", "programming",
    "personalfinance", "investing", "wallstreetbets",
    "science", "worldnews", "Futurology",
    "gadgets", "dataisbeautiful", "cryptocurrency",
]

POSTS_PER_SUBREDDIT = 500          # tune as needed (mind API rate limits)
LISTING_TYPES = ["hot", "top", "new"]  # diversify sampling
OUTPUT_PATH = "../data/raw_reddit_posts.csv"

FIELDNAMES = [
    "post_id", "title", "author", "subreddit", "upvotes",
    "upvote_ratio", "num_comments", "created_utc", "post_url",
    "permalink", "selftext", "is_self", "over_18", "flair",
]


def get_reddit_client():
    try:
        import praw
    except ImportError:
        sys.exit(
            "praw is not installed. Run: pip install praw --break-system-packages"
        )

    client_id = os.environ.get("REDDIT_CLIENT_ID")
    client_secret = os.environ.get("REDDIT_CLIENT_SECRET")
    user_agent = os.environ.get("REDDIT_USER_AGENT")

    if not all([client_id, client_secret, user_agent]):
        sys.exit(
            "Missing Reddit API credentials.\n"
            "Set REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT "
            "as environment variables.\n"
            "Get them at: https://www.reddit.com/prefs/apps\n\n"
            "No API access yet? Use 02_synthetic_data_generator.py instead — "
            "it produces a realistic dataset with the same schema so the "
            "rest of the project runs unchanged."
        )

    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )


def collect_posts(reddit):
    rows = []
    seen_ids = set()

    for sub_name in SUBREDDITS:
        subreddit = reddit.subreddit(sub_name)
        for listing in LISTING_TYPES:
            try:
                if listing == "hot":
                    generator = subreddit.hot(limit=POSTS_PER_SUBREDDIT)
                elif listing == "top":
                    generator = subreddit.top(time_filter="month", limit=POSTS_PER_SUBREDDIT)
                else:
                    generator = subreddit.new(limit=POSTS_PER_SUBREDDIT)

                for post in generator:
                    if post.id in seen_ids:
                        continue
                    seen_ids.add(post.id)
                    rows.append({
                        "post_id": post.id,
                        "title": post.title,
                        "author": str(post.author) if post.author else "[deleted]",
                        "subreddit": sub_name,
                        "upvotes": post.score,
                        "upvote_ratio": post.upvote_ratio,
                        "num_comments": post.num_comments,
                        "created_utc": datetime.fromtimestamp(
                            post.created_utc, tz=timezone.utc
                        ).isoformat(),
                        "post_url": post.url,
                        "permalink": f"https://reddit.com{post.permalink}",
                        "selftext": (post.selftext or "").replace("\n", " ")[:2000],
                        "is_self": post.is_self,
                        "over_18": post.over_18,
                        "flair": post.link_flair_text or "",
                    })
                print(f"  collected {sub_name}/{listing}: running total {len(rows)}")
                time.sleep(1)  # be polite to the API
            except Exception as e:
                print(f"  ! error on r/{sub_name} [{listing}]: {e}")
    return rows


def main():
    print("Viral Vortex — Reddit Data Collector")
    reddit = get_reddit_client()
    rows = collect_posts(reddit)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nDone. Wrote {len(rows)} posts to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
