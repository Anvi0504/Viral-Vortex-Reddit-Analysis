-- ============================================================
-- Viral Vortex — Business Question SQL Queries
-- Run against reddit_posts (SQLite / MySQL / PostgreSQL compatible)
-- ============================================================

-- Q1. What topics are currently trending? (last 30 days, by total engagement)
SELECT
    topic_category,
    COUNT(*)                       AS post_count,
    SUM(upvotes)                   AS total_upvotes,
    SUM(num_comments)              AS total_comments,
    ROUND(AVG(engagement_score),1) AS avg_engagement_score
FROM reddit_posts
WHERE created_utc >= date('now', '-30 day')
GROUP BY topic_category
ORDER BY avg_engagement_score DESC;


-- Q2. Which posts receive the highest engagement? (Top 20)
SELECT
    title, subreddit, author, upvotes, num_comments, engagement_score, created_utc
FROM reddit_posts
ORDER BY engagement_score DESC
LIMIT 20;


-- Q3. What is the best time to post? (by hour of day)
SELECT
    posting_hour,
    COUNT(*)                       AS post_count,
    ROUND(AVG(upvotes),1)          AS avg_upvotes,
    ROUND(AVG(num_comments),1)     AS avg_comments,
    ROUND(AVG(engagement_score),1) AS avg_engagement_score
FROM reddit_posts
GROUP BY posting_hour
ORDER BY avg_engagement_score DESC;

-- Q3b. Best time to post, by day-period bucket
SELECT
    day_period,
    ROUND(AVG(engagement_score),1) AS avg_engagement_score,
    COUNT(*)                       AS post_count
FROM reddit_posts
GROUP BY day_period
ORDER BY avg_engagement_score DESC;

-- Q3c. Best day of week to post
SELECT
    posting_day_of_week,
    ROUND(AVG(engagement_score),1) AS avg_engagement_score,
    COUNT(*)                       AS post_count
FROM reddit_posts
GROUP BY posting_day_of_week
ORDER BY avg_engagement_score DESC;


-- Q4. Which communities (subreddits) perform best?
SELECT
    subreddit,
    COUNT(*)                        AS post_count,
    ROUND(AVG(upvotes),1)           AS avg_upvotes,
    ROUND(AVG(num_comments),1)      AS avg_comments,
    ROUND(AVG(engagement_score),1)  AS avg_engagement_score,
    ROUND(AVG(upvote_ratio),2)      AS avg_upvote_ratio
FROM reddit_posts
GROUP BY subreddit
ORDER BY avg_engagement_score DESC;

-- Q4b. Which creators (authors) perform best? (min 3 posts to avoid one-hit outliers)
SELECT
    author,
    COUNT(*)                        AS post_count,
    ROUND(AVG(engagement_score),1)  AS avg_engagement_score,
    SUM(upvotes)                    AS total_upvotes
FROM reddit_posts
WHERE author != '[deleted]'
GROUP BY author
HAVING COUNT(*) >= 3
ORDER BY avg_engagement_score DESC
LIMIT 20;


-- Q5. Engagement trend over time (weekly)
SELECT
    strftime('%Y-%W', created_utc)  AS year_week,
    COUNT(*)                        AS post_count,
    SUM(upvotes)                    AS total_upvotes,
    ROUND(AVG(engagement_score),1)  AS avg_engagement_score
FROM reddit_posts
GROUP BY year_week
ORDER BY year_week;


-- Q6. Keyword / topic growth over time (AI-related share of posts, weekly)
SELECT
    strftime('%Y-%W', created_utc)                           AS year_week,
    COUNT(*)                                                  AS total_posts,
    SUM(CASE WHEN is_ai_related THEN 1 ELSE 0 END)            AS ai_posts,
    ROUND(100.0 * SUM(CASE WHEN is_ai_related THEN 1 ELSE 0 END) / COUNT(*), 1) AS ai_share_pct
FROM reddit_posts
GROUP BY year_week
ORDER BY year_week;


-- Q7. Virality tier breakdown by topic (what % of each topic goes viral?)
SELECT
    topic_category,
    virality_tier,
    COUNT(*) AS post_count
FROM reddit_posts
GROUP BY topic_category, virality_tier
ORDER BY topic_category,
    CASE virality_tier
        WHEN 'Viral (top 5%)' THEN 1
        WHEN 'High (top 20%)' THEN 2
        WHEN 'Medium (top 50%)' THEN 3
        ELSE 4
    END;


-- Q8. Does title length / word count correlate with engagement?
SELECT
    CASE
        WHEN title_word_count <= 6  THEN '1. Short (<=6 words)'
        WHEN title_word_count <= 12 THEN '2. Medium (7-12 words)'
        ELSE '3. Long (13+ words)'
    END AS title_length_bucket,
    COUNT(*)                        AS post_count,
    ROUND(AVG(engagement_score),1)  AS avg_engagement_score
FROM reddit_posts
GROUP BY title_length_bucket
ORDER BY title_length_bucket;


-- Q9. Self posts vs link posts — which performs better?
SELECT
    content_type,
    COUNT(*)                        AS post_count,
    ROUND(AVG(engagement_score),1)  AS avg_engagement_score,
    ROUND(AVG(num_comments),1)      AS avg_comments
FROM reddit_posts
GROUP BY content_type;


-- Q10. Top-level KPI summary (single-row dashboard header)
SELECT
    COUNT(*)                                    AS total_posts,
    SUM(upvotes)                                AS total_upvotes,
    ROUND(AVG(num_comments),1)                  AS avg_comments,
    COUNT(DISTINCT subreddit)                   AS communities_covered,
    COUNT(DISTINCT author)                      AS unique_creators,
    ROUND(AVG(upvote_ratio),2)                  AS avg_upvote_ratio,
    ROUND(100.0 * SUM(CASE WHEN is_ai_related THEN 1 ELSE 0 END) / COUNT(*), 1) AS ai_related_pct
FROM reddit_posts;
