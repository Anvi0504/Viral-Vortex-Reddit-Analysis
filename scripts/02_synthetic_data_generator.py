"""
Viral Vortex - Synthetic Reddit Dataset Generator
====================================================
Generates a realistic Reddit posts dataset with the SAME schema that
01_reddit_collector.py produces, so the rest of the pipeline (cleaning,
feature engineering, SQL loading, KPIs, dashboard) is identical whether
you're using live API data or this demo dataset.

The generation logic bakes in believable, learnable patterns (not pure
randomness) so the EDA / KPI stages have real signal to discover:
  - AI/tech topics get an engagement boost
  - Evening posts (6-10pm) outperform early morning posts
  - Tech subreddits outperform finance subreddits on average
  - Certain keywords in titles correlate with higher scores
  - Weekends behave differently from weekdays
  - Occasional missing/dirty data, to give the cleaning stage real work

Run: python 02_synthetic_data_generator.py
"""

import csv
import os
import random
import numpy as np
from datetime import datetime, timedelta, timezone

random.seed(42)
np.random.seed(42)

OUTPUT_PATH = "../data/raw_reddit_posts.csv"
N_POSTS = 6000

SUBREDDITS = {
    # subreddit: (category, base_engagement_multiplier)
    "MachineLearning":  ("AI/Tech", 1.55),
    "artificial":       ("AI/Tech", 1.60),
    "technology":       ("AI/Tech", 1.25),
    "programming":      ("AI/Tech", 1.10),
    "gadgets":          ("AI/Tech", 1.05),
    "dataisbeautiful":  ("AI/Tech", 1.15),
    "Futurology":       ("AI/Tech", 1.20),
    "science":          ("Science", 1.05),
    "worldnews":        ("News", 1.30),
    "personalfinance":  ("Finance", 0.75),
    "investing":        ("Finance", 0.80),
    "wallstreetbets":   ("Finance", 1.10),  # meme-driven spikes
    "cryptocurrency":   ("Finance", 0.95),
}

AI_KEYWORDS = ["AI", "ChatGPT", "GPT-5", "machine learning", "neural network",
               "LLM", "OpenAI", "Claude", "artificial intelligence", "robot",
               "automation", "deep learning"]
HIGH_PERF_KEYWORDS = ["breakthrough", "just released", "huge", "insane",
                       "you won't believe", "official", "leaked", "banned",
                       "record", "warning", "urgent", "explained"]
GENERIC_TOPICS = ["startup", "market", "update", "review", "guide", "study",
                   "report", "policy", "app", "device", "chip", "security",
                   "election", "regulation", "earnings", "layoffs", "merger"]

TITLE_TEMPLATES = [
    "{kw} is changing everything about {topic}",
    "New study: {kw} outperforms expectations in {topic}",
    "{topic} {kw} {topic2}: what you need to know",
    "Just tried {kw} for {topic} - here's what happened",
    "{kw}: the {topic} {topic2} nobody saw coming",
    "Why {topic} companies are betting big on {kw}",
    "{kw} {topic} sees {topic2} after latest announcement",
    "Ask r/: best {topic} resources for learning {kw}?",
    "{topic} {kw} explained in 5 minutes",
    "Breaking: {kw} {topic} {topic2}",
    "My honest opinion on {kw} and the future of {topic}",
    "{topic} vs {topic2}: which one actually uses {kw} better",
]

AUTHORS = [f"user_{i}" for i in range(1, 900)] + [
    "tech_insider", "data_nerd_23", "quant_trader", "ai_curious",
    "finance_guru", "the_analyst", "code_wanderer", "future_watch",
]

FLAIRS = ["Discussion", "News", "Analysis", "Question", "Opinion", "", "", ""]


def random_title():
    kw_pool = AI_KEYWORDS + HIGH_PERF_KEYWORDS if random.random() < 0.35 else HIGH_PERF_KEYWORDS
    kw = random.choice(kw_pool)
    topic = random.choice(GENERIC_TOPICS)
    topic2 = random.choice(GENERIC_TOPICS)
    template = random.choice(TITLE_TEMPLATES)
    title = template.format(kw=kw, topic=topic, topic2=topic2)
    return title.strip().capitalize()


def sample_created_time():
    # Spread posts across the last 180 days
    days_back = random.randint(0, 180)
    # Hour distribution: skew toward evening (18-22h) with realistic full-day spread
    hour_weights = np.array([
        1, 1, 1, 1, 1, 1,      # 0-5   overnight, low
        2, 3, 4, 5, 5, 6,      # 6-11  morning ramp-up
        6, 6, 5, 5, 6, 7,      # 12-17 daytime
        9, 10, 9, 8, 5, 3,     # 18-23 evening peak
    ], dtype=float)
    hour_weights /= hour_weights.sum()
    hour = np.random.choice(range(24), p=hour_weights)
    minute = random.randint(0, 59)
    dt = datetime.now(timezone.utc) - timedelta(days=days_back)
    dt = dt.replace(hour=int(hour), minute=minute, second=random.randint(0, 59), microsecond=0)
    return dt


def generate_post(post_id_num):
    subreddit = random.choice(list(SUBREDDITS.keys()))
    category, base_mult = SUBREDDITS[subreddit]

    title = random_title()
    title_lower = title.lower()

    created = sample_created_time()
    hour = created.hour
    weekday = created.weekday()  # 0=Mon

    # ---- engagement model (log-normal base * multipliers + noise) ----
    base = np.random.lognormal(mean=4.0, sigma=1.1)  # base upvotes ~ tens to low thousands

    mult = base_mult

    if any(kw.lower() in title_lower for kw in AI_KEYWORDS):
        mult *= 1.6  # AI topics get a real boost

    if any(kw.lower() in title_lower for kw in HIGH_PERF_KEYWORDS):
        mult *= 1.25

    # Evening posts (18-22h UTC-equivalent) outperform early morning (0-6h)
    if 18 <= hour <= 22:
        mult *= 1.35
    elif 0 <= hour <= 6:
        mult *= 0.55
    elif 7 <= hour <= 11:
        mult *= 0.85

    # Weekends slightly lower for professional/finance subs, higher for others
    if weekday >= 5:
        mult *= 0.9 if category == "Finance" else 1.05

    # wallstreetbets occasional viral meme spike
    if subreddit == "wallstreetbets" and random.random() < 0.05:
        mult *= random.uniform(5, 15)

    upvotes = max(0, int(base * mult * random.uniform(0.7, 1.3)))
    upvote_ratio = round(min(0.99, max(0.5, np.random.normal(0.85, 0.08))), 2)

    # comments roughly correlated with upvotes but noisier
    num_comments = max(0, int(upvotes * np.random.uniform(0.03, 0.18) + np.random.poisson(3)))

    author = random.choice(AUTHORS)
    is_self = random.random() < 0.55
    over_18 = random.random() < 0.02
    flair = random.choice(FLAIRS)
    selftext = ("Full discussion inside — sharing details, context and sources for the community. "
                * random.randint(1, 4)) if is_self and random.random() < 0.7 else ""

    post_id = f"t3_{post_id_num:06d}"
    url = f"https://example.com/article/{post_id_num}" if not is_self else f"https://reddit.com/r/{subreddit}/comments/{post_id_num}"
    permalink = f"https://reddit.com/r/{subreddit}/comments/{post_id_num}/"

    row = {
        "post_id": post_id,
        "title": title,
        "author": author,
        "subreddit": subreddit,
        "upvotes": upvotes,
        "upvote_ratio": upvote_ratio,
        "num_comments": num_comments,
        "created_utc": created.isoformat(),
        "post_url": url,
        "permalink": permalink,
        "selftext": selftext,
        "is_self": is_self,
        "over_18": over_18,
        "flair": flair,
    }

    # ---- inject realistic messiness for the cleaning stage to handle ----
    r = random.random()
    if r < 0.015:
        row["author"] = ""  # missing author
    elif r < 0.03:
        row["num_comments"] = ""  # missing value
    elif r < 0.04:
        row["title"] = "   " + row["title"] + "   "  # whitespace
    elif r < 0.05:
        row["upvote_ratio"] = ""  # missing
    elif r < 0.052:
        row["upvotes"] = -1  # bad data

    return row


def main():
    print("Viral Vortex — Synthetic Data Generator")
    print(f"Generating {N_POSTS} posts across {len(SUBREDDITS)} subreddits...")

    rows = [generate_post(i) for i in range(1, N_POSTS + 1)]

    # inject a small number of exact duplicates (common in real scraped data)
    dupes = random.sample(rows, k=int(N_POSTS * 0.01))
    rows.extend(dupes)
    random.shuffle(rows)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    fieldnames = list(rows[0].keys())
    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Done. Wrote {len(rows)} rows (incl. {len(dupes)} duplicates) to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
