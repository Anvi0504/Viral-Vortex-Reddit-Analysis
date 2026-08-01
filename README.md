# 🌀 Viral Vortex — Social Media Trend Intelligence Dashboard

An end-to-end data analytics project that analyzes Reddit content to discover
what makes posts go viral — and turns that into concrete publishing
recommendations for marketing teams.

**Live deliverable:** `streamlit_app/` — run `streamlit run app.py` for a
full interactive, multi-page dashboard. (Power BI build kit and a static
HTML prototype are also included — see Section 7.)

---

## 1. Business Problem

Marketing agencies and businesses spend heavily on social media campaigns but
often don't know:
- Which content performs best
- Which topics attract the most audience
- When to publish posts
- Which communities to target

**Viral Vortex** answers these questions by collecting Reddit post data,
engineering engagement features, and surfacing the patterns that separate a
post that gets 20 upvotes from one that gets 20,000.

---

## 2. Project Workflow

| Step | Script | What it does |
|---|---|---|
| 1. Collect | `scripts/01_reddit_collector.py` | Live Reddit API collection via PRAW (needs API keys) |
| 1b. Demo data | `scripts/02_synthetic_data_generator.py` | Generates a realistic 6,000-post dataset with the same schema, so the project runs with zero setup |
| 2. Clean | `scripts/03_data_cleaning.py` | Dedup, missing values, invalid numbers, timestamp parsing, NSFW filtering |
| 3. Feature engineer | `scripts/04_feature_engineering.py` | posting_hour, title_length, topic tagging, engagement_score, virality_tier, etc. |
| 4. Load to SQL | `scripts/05_load_to_sql.py` | Loads the featured dataset into a SQLite DB (`data/viral_vortex.db`) |
| 5. SQL analysis | `sql/01_schema.sql`, `sql/02_analysis_queries.sql` | Schema + 10 business-question queries, portable to MySQL/PostgreSQL |
| 6. KPIs | `scripts/06_kpi_summary.py` | Computes all dashboard KPIs, exports JSON + CSV |
| 7. EDA | `scripts/07_eda_analysis.py` | 6 charts + keyword-frequency analysis of high-performing titles |
| 8. Dashboard | `streamlit_app/` (primary) + `powerbi/` + `dashboard/*.html` | See Section 7 — Streamlit, Power BI, and static HTML options |

Run them in order from inside `scripts/`:

```bash
pip install pandas numpy matplotlib seaborn praw --break-system-packages

python 02_synthetic_data_generator.py   # or 01_reddit_collector.py with real API keys
python 03_data_cleaning.py
python 04_feature_engineering.py
python 05_load_to_sql.py
python 06_kpi_summary.py
python 07_eda_analysis.py
```

Then launch the dashboard:

```bash
cd ../streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

---

## 3. Data

**Columns collected:** post_id, title, author, subreddit, upvotes, upvote_ratio,
num_comments, created_utc, post_url, permalink, selftext, is_self, over_18, flair.

**Engineered features:** posting_hour, posting_day_of_week, is_weekend,
day_period, title_length, title_word_count, has_question_mark, has_number,
topic_category, is_ai_related, content_type, engagement_score,
comments_per_upvote, virality_tier.

**engagement_score** is the primary KPI used throughout the project:
`engagement_score = upvotes + (num_comments × 4)` — comments are weighted
higher because they represent deeper engagement than a passive upvote.

**Dataset used in this build:** 6,000 raw posts → 5,880 after cleaning (3.0%
removed: duplicates, invalid values, NSFW content) across 13 subreddits and
908 unique authors, spanning a 6-month window.

> To connect this to **live** Reddit data instead of the demo dataset: create
> an app at reddit.com/prefs/apps, set `REDDIT_CLIENT_ID`,
> `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT` as environment variables, and
> run `01_reddit_collector.py`. Everything downstream (cleaning → dashboard)
> works unchanged because the schema is identical.

---

## 4. Business Insights (from this dataset)

1. **AI & Machine Learning content dominates engagement.** Posts tagged
   AI/ML average an engagement score of **318.5** — the highest of any topic
   category, and ~44% above the lowest-performing category (Corporate &
   Business, 218.0). AI-related posts make up **30.7%** of all posts
   collected.

2. **Evening is the best time to post.** The 18:00–22:00 window
   significantly outperforms the rest of the day, peaking at **19:00
   (avg. engagement 347.6)**. Evening posts overall average **308.3** vs.
   just **188.8** for morning posts (5:00–11:00) — a **63% gap**.

3. **Some communities consistently outperform others.** r/artificial
   (381.8 avg. engagement) and r/MachineLearning (333.3) lead the pack,
   while r/personalfinance (156.2) and r/investing (184.6) trail well
   behind — tech-oriented communities outperform finance-oriented ones by
   roughly **2×**.

4. **Short titles slightly outperform long ones.** Titles of 6 words or
   fewer average **274.7** engagement vs. **251.5** for medium-length
   titles (7–12 words) — punchy, direct titles edge out explanatory ones.

5. **Certain keywords recur in high-performing posts.** Titles that score
   in the top 20% of engagement disproportionately contain words like
   *"explained," "study," "learning," "update,"* and *"policy"* —
   suggesting explanatory/authoritative framing outperforms vague hype
   language.

6. **Self posts and link posts perform almost identically** (256.3 vs.
   256.8 avg. engagement) — format matters far less than topic and timing.

7. **A small share of posts drives outsized results.** The top 5% of posts
   (the "Viral" tier) account for a disproportionate share of total
   upvotes — reinforcing that virality is concentrated, not evenly spread.

---

## 5. Business Recommendations

- **Publish in the 18:00–22:00 window**, targeting 19:00 specifically, to
  capture the evening engagement peak — avoid the 00:00–06:00 dead zone.
- **Prioritize AI/tech topics** in the content calendar; they consistently
  out-engage finance and general-interest content in this audience.
- **Target tech-forward communities** (r/artificial, r/MachineLearning,
  r/dataisbeautiful) over finance-adjacent ones when engagement is the goal.
- **Keep titles short and direct** (under ~6 words performs best) and lean
  on explanatory framing ("X explained," "new study on X") rather than
  clickbait language.
- **Don't over-invest in format** (self-post vs. link) — the topic and
  timing decisions matter far more than the post type.
- **Expect a power-law outcome**: budget campaigns assuming most posts will
  be modest performers and a small number will drive the majority of reach
  — plan volume accordingly rather than betting everything on one post.

---

## 6. SQL Analysis

All business questions are answered directly in SQL — see
`sql/02_analysis_queries.sql` for the full set (trending topics, best
posting time, top creators/communities, weekly trend, keyword growth,
title-length correlation, content-type comparison, and a single-row KPI
summary query). The schema (`sql/01_schema.sql`) is written for
MySQL/PostgreSQL; the project also loads it into a local SQLite database
(`data/viral_vortex.db`) so every query is runnable immediately with no
server setup:

```bash
sqlite3 data/viral_vortex.db < sql/02_analysis_queries.sql
```

---

## 7. Dashboard — three ways to view it

### Option A: Streamlit (recommended — fully working, runs immediately)

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

A 6-page interactive dashboard (Overview, Trending Topics, Best Time to
Post, Communities & Creators, Keyword Analysis, Top Posts) with shared
sidebar filters (date range, subreddit, topic, day period) that update
every chart live. Self-contained — ships with its own copy of the data —
so it also deploys directly to
[Streamlit Community Cloud](https://streamlit.io/cloud) with no extra
setup. See `streamlit_app/README.md` for details.

### Option B: Power BI (native `.pbix`, build-it-yourself)

The `powerbi/` folder contains everything needed to build the dashboard
natively in **Power BI Desktop** — a star-schema data model
(`fact_reddit_posts.csv` + `dim_date.csv` + `dim_subreddit.csv`), 20+
pre-written DAX measures (`measures.dax`), a custom dark theme
(`viral_vortex_theme.json`), and a page-by-page build guide
(`DASHBOARD_BUILD_GUIDE.md`).

> **Note on `.pbix`:** Power BI's file format is a proprietary binary tied
> to Power BI Desktop, so it can't be generated by a script — it has to be
> assembled in the Power BI Desktop app itself. The build guide gets you
> there in about 20 minutes of drag-and-drop: load the 3 CSVs, wire up 2
> relationships, paste in the DAX measures, apply the theme, add the
> visuals listed page by page.

### Option C: Static HTML prototype (zero setup, view in any browser)

`dashboard/viral_vortex_dashboard.html` — a single self-contained file
with the data embedded, built with Chart.js. Just open it in a browser.

**Dashboard features (all three versions):** total posts, total upvotes,
avg comments, most popular topics, best posting time, top communities, top
creators, engagement trends, keyword analysis, filters by date/category/
subreddit.

---

## 8. Project Structure

```
viral-vortex/
├── README.md
├── data/
│   ├── raw_reddit_posts.csv
│   ├── cleaned_reddit_posts.csv
│   ├── featured_reddit_posts.csv
│   └── viral_vortex.db
├── scripts/
│   ├── 01_reddit_collector.py
│   ├── 02_synthetic_data_generator.py
│   ├── 03_data_cleaning.py
│   ├── 04_feature_engineering.py
│   ├── 05_load_to_sql.py
│   ├── 06_kpi_summary.py
│   └── 07_eda_analysis.py
├── sql/
│   ├── 01_schema.sql
│   └── 02_analysis_queries.sql
├── outputs/
│   ├── kpi_summary.json / .csv
│   ├── top_keywords_high_performing.csv
│   └── charts/ (6 PNG charts from EDA)
├── streamlit_app/
│   ├── app.py  (Overview page)
│   ├── pages/  (5 additional pages)
│   ├── utils/  (data_loader.py, sidebar.py)
│   ├── data/   (self-contained CSV copy)
│   ├── .streamlit/config.toml  (theme)
│   └── requirements.txt
├── powerbi/
│   ├── fact_reddit_posts.csv
│   ├── dim_date.csv
│   ├── dim_subreddit.csv
│   ├── measures.dax
│   ├── viral_vortex_theme.json
│   ├── power_query_m.txt
│   └── DASHBOARD_BUILD_GUIDE.md
└── dashboard/
    └── viral_vortex_dashboard.html  (static HTML prototype)
```

---

## 9. Skills Demonstrated

Data Collection (API) · Data Cleaning & Preprocessing · Exploratory Data
Analysis · SQL Querying · Feature Engineering · KPI Design · Data
Visualization · Business Intelligence · Data Storytelling · Dashboard
Development

---

## 10. Technologies

Python (Pandas, NumPy, Matplotlib, Seaborn) · SQL (SQLite / MySQL /
PostgreSQL-compatible) · Reddit API (PRAW) · Streamlit + Plotly
(interactive dashboard) · Chart.js (static prototype) · Power BI (guide
provided) · Git & GitHub

---

## 11. Git & GitHub Setup

This project ships as an already-initialized git repo (one commit, clean
history). To push it to your own GitHub:

```bash
# 1. Create a new empty repo on GitHub (no README/license — you already have one)
#    e.g. via github.com/new, name it "viral-vortex"

# 2. From inside the project folder:
git remote add origin https://github.com/<your-username>/viral-vortex.git
git branch -M main
git push -u origin main
```

Notes:
- `.gitignore` already excludes `.env`, `__pycache__/`, and virtual
  environments.
- `.env.example` documents the three Reddit API variables you need —
  copy it to `.env`, fill in real values, and never commit `.env` itself.
- `requirements.txt` lists all Python dependencies
  (`pip install -r requirements.txt`).
- The repo currently includes the generated demo dataset
  (`data/*.csv`, `data/viral_vortex.db`) so the project is fully reviewable
  without running anything. If you switch to live API data and it grows
  large, uncomment the `data/` lines in `.gitignore` and use
  [Git LFS](https://git-lfs.com/) or keep raw data out of version control
  entirely — a common pattern for portfolio repos.
