# Viral Vortex — Streamlit Dashboard

An interactive, multi-page Streamlit dashboard for the Viral Vortex project.
Self-contained: the dataset ships inside `data/`, so this folder runs on
its own (and deploys directly to [Streamlit Community Cloud](https://streamlit.io/cloud)
with zero extra setup).

## Run locally

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

Opens at `http://localhost:8501`.

## Pages

| Page | What it answers |
|---|---|
| **Overview** (`app.py`) | Total posts/upvotes/comments, best time to post, top communities, trending topics, engagement trend — the one-screen summary |
| **📈 Trending Topics** | Which topics are growing, topic share over time, volume vs. engagement |
| **⏰ Best Time to Post** | Hour-of-day, day-period, day-of-week, and an hour×weekday heatmap |
| **🏆 Communities & Creators** | Subreddit leaderboard, top creators (with a minimum-post-count filter) |
| **🔑 Keyword Analysis** | Keyword frequency in high-performing titles, title-length and content-type comparisons |
| **📊 Top Posts** | Searchable, sortable table of every post, plus virality-tier breakdown |

## Filters

The sidebar (present on every page, state shared across pages) filters by:
- Date range
- Subreddit (multi-select)
- Topic category (multi-select)
- Day period (multi-select)

All charts and KPIs on the page you're viewing update immediately when you
change a filter — no page reload.

## Deploying to Streamlit Community Cloud

1. Push this `streamlit_app/` folder (or the whole repo) to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io), connect the repo.
3. Set the main file path to `streamlit_app/app.py`.
4. Deploy — no secrets or environment variables are required since this
   app reads only the local CSVs in `data/`.

## Regenerating the data

This app reads a static snapshot (`data/featured_reddit_posts.csv`) copied
from the main pipeline. To refresh it with new data, re-run the pipeline
in `../scripts/` (steps 02 → 04) and re-copy the output:

```bash
cd ../scripts
python 02_synthetic_data_generator.py   # or 01_reddit_collector.py for live data
python 03_data_cleaning.py
python 04_feature_engineering.py
cp ../data/featured_reddit_posts.csv ../streamlit_app/data/
```
