# Viral Vortex — Power BI Dashboard Build Guide

Follow this in order. Total time: ~20-30 minutes. By the end you'll have a
4-page `.pbix` with the same insights as the HTML prototype, built natively
in Power BI with proper DAX measures and a star-schema data model.

---

## Step 1 — Load the data

1. Open **Power BI Desktop** → **Get Data → Text/CSV**.
2. Import all three files from the `powerbi/` folder:
   - `fact_reddit_posts.csv` (the main fact table — 5,880 rows)
   - `dim_date.csv` (date dimension — 181 rows)
   - `dim_subreddit.csv` (community category lookup — 13 rows)
3. On each import, click **Transform Data** instead of Load, and verify
   column types match `power_query_m.txt` (Power BI usually auto-detects
   these correctly since the CSVs are pre-typed — just confirm `created_utc`
   is Date/Time/Timezone, `posting_date`/`date` are Date, and all `is_*` /
   `has_*` columns are True/False, not text).
4. Click **Close & Apply**.

## Step 2 — Build the data model (star schema)

Go to the **Model** view (left sidebar icon) and create these relationships:

| From | To | Cardinality | Cross-filter |
|---|---|---|---|
| `fact_reddit_posts[date_key]` | `dim_date[date_key]` | Many-to-one | Single |
| `fact_reddit_posts[subreddit]` | `dim_subreddit[subreddit]` | Many-to-one | Single |

Drag `date_key` from the fact table onto `date_key` in `dim_date` to create
each relationship (Power BI usually auto-detects these — just confirm they
exist and are set to Single direction).

This star schema is what a hiring manager expects to see in a data-analyst
portfolio piece — it's the difference between "imported a CSV" and "built a
model."

## Step 3 — Add the DAX measures

Select `fact_reddit_posts` in the Fields pane → **New Measure**, and paste
in each block from `measures.dax` one at a time (about 20 measures total).
After adding them all, multi-select them in the Fields pane, right-click →
**Properties**, and set **Display folder** to `_Measures` to keep the field
list tidy.

## Step 4 — Apply the theme

**View tab → Themes → Browse for themes** → select `viral_vortex_theme.json`.
This sets the dark background, the pink/orange/teal accent palette, and
card/table styling across every visual you add from here on.

## Step 5 — Build the pages

### Page 1: Overview

**Layout:** KPI card row across the top, two chart panels below.

- **Card visuals** (6 across the top row): `[Total Posts]`,
  `[Total Upvotes]`, `[Avg Comments]`, `[Total Communities]`,
  `[Total Creators]`, `[AI Related %]`
- **Clustered bar chart** (left half): Axis = `subreddit`, Value =
  `[Avg Engagement Score]`, sorted descending — answers *"which communities
  perform best?"*
- **Line chart** (right half): Axis = `dim_date[year_week]`, Value =
  `[Weekly Avg Engagement]`, secondary line for `[AI Related %]` on a
  secondary axis — answers *"which topics are growing over time?"*
- **Slicers** (top of page, horizontal): `subreddit`, `topic_category`,
  `dim_date[month_year]` — set these as **Sync Slicers** (Format tab → Sync
  Slicers) across all 4 pages so filters persist.

### Page 2: Timing — "When to Post"

- **Clustered column chart**: Axis = `posting_hour`, Value =
  `[Avg Engagement Score]` — this is the core "best time to post" visual.
  Add a **Top N filter** or just sort descending and eyeball the 18:00-22:00
  peak.
- **Donut chart**: Legend = `day_period`, Value = `[Avg Engagement Score]`
- **Column chart**: Axis = `posting_day_of_week` (sort by
  `day_of_week_num` from `dim_date` via **Sort by column**), Value =
  `[Avg Engagement Score]`
- **Card**: `[Evening vs Morning Uplift %]` — the single most quotable stat
  on this page.

### Page 3: Topics & Keywords

- **Bar + line combo chart**: Axis = `topic_category`, Column value =
  `[Total Posts]`, Line value = `[Avg Engagement Score]` — shows volume vs.
  quality in one visual.
- **Table**: `topic_category`, `virality_tier`, count of `post_id` — set
  as a Matrix visual with `topic_category` on rows and `virality_tier` on
  columns for a heatmap-style cross-tab (use conditional formatting /
  background color scales on the values).
- **Word cloud or table**: import the free "Word Cloud" custom visual from
  AppSource, feed it `outputs/top_keywords_high_performing.csv` (import as
  a 4th table) with `keyword` as category and `frequency` as value. If you'd
  rather avoid a custom visual, a simple sorted bar chart works too.

### Page 4: Communities & Top Posts

- **Table**: `subreddit`, `community_category` (from `dim_subreddit`),
  `[Total Posts]`, `[Avg Engagement Score]`, `[Avg Upvotes]` — sortable
  leaderboard.
- **Table** (top creators): `author`, `[Creator Post Count]`,
  `[Creator Avg Engagement]` — add a **visual-level filter**:
  `Creator Post Count >= 3` to exclude one-hit outliers.
- **Table** (top posts): `title`, `subreddit`, `upvotes`, `num_comments`,
  `engagement_score`, `created_utc` — sort by `engagement_score` descending,
  Top N filter = 20.

## Step 6 — Polish

- **Page navigation:** Insert → Buttons → Blank, one per page, or use the
  built-in Page Navigator visual for a tab bar.
- **Tooltips:** For the hour-of-day chart, add a tooltip page showing the
  top 3 posts from that hour (Format → Tooltip → Report page tooltip).
- **Title text box** per page using the theme's accent color (`#FF3D71`)
  matching the "Viral Vortex" branding.
- **Publish:** Home → Publish → select your workspace. Share the link or
  export to PDF for a static portfolio sample.

## Validation checkpoints (numbers you should see)

Use these to confirm your model and measures are wired correctly —
they're the real output from this dataset:

| Metric | Expected value |
|---|---|
| `[Total Posts]` | 5,880 |
| `[Total Upvotes]` | 1,028,221 |
| `[Avg Comments]` | 20.4 |
| `[Total Communities]` | 13 |
| `[Total Creators]` | 908 |
| `[AI Related %]` | 30.7% |
| Best posting hour | 19:00 (avg engagement ≈ 347.6) |
| Top community | r/artificial (avg engagement ≈ 381.8) |
| Top topic | AI & Machine Learning (avg engagement ≈ 318.5) |

If your numbers are close but not exact, check whether a slicer is still
active from a previous session (Home → Reset to Default).

---

## Files in this folder

| File | Purpose |
|---|---|
| `fact_reddit_posts.csv` | Main fact table — one row per post |
| `dim_date.csv` | Date dimension for time intelligence |
| `dim_subreddit.csv` | Community category lookup |
| `measures.dax` | All DAX measures, copy-paste ready |
| `viral_vortex_theme.json` | Custom Power BI theme (import via View → Themes) |
| `power_query_m.txt` | Reference M code for import / DB connection |
| `DASHBOARD_BUILD_GUIDE.md` | This file |
