-- ============================================================
-- Viral Vortex — Database Schema
-- Compatible with MySQL / PostgreSQL (minor type tweaks noted)
-- ============================================================

DROP TABLE IF EXISTS reddit_posts;

CREATE TABLE reddit_posts (
    post_id             VARCHAR(20)     PRIMARY KEY,
    title               VARCHAR(500)    NOT NULL,
    author              VARCHAR(100),
    subreddit           VARCHAR(100)    NOT NULL,
    upvotes             INT             NOT NULL,
    upvote_ratio        DECIMAL(4,2),
    num_comments        INT             NOT NULL,
    created_utc         TIMESTAMP       NOT NULL,
    post_url            VARCHAR(1000),
    permalink           VARCHAR(1000),
    selftext            TEXT,
    is_self             BOOLEAN,
    over_18             BOOLEAN,
    flair               VARCHAR(100),

    -- engineered features
    posting_hour        SMALLINT,
    posting_day_of_week VARCHAR(10),
    posting_date        DATE,
    is_weekend          BOOLEAN,
    day_period          VARCHAR(20),
    title_length        INT,
    title_word_count    INT,
    has_question_mark   BOOLEAN,
    has_number           BOOLEAN,
    topic_category       VARCHAR(50),
    is_ai_related         BOOLEAN,
    content_type          VARCHAR(20),
    engagement_score      DECIMAL(10,1),
    comments_per_upvote   DECIMAL(8,4),
    virality_tier          VARCHAR(20)
);

-- Indexes for common analytical filters
CREATE INDEX idx_posts_subreddit  ON reddit_posts (subreddit);
CREATE INDEX idx_posts_created    ON reddit_posts (created_utc);
CREATE INDEX idx_posts_topic      ON reddit_posts (topic_category);
CREATE INDEX idx_posts_hour       ON reddit_posts (posting_hour);
CREATE INDEX idx_posts_virality   ON reddit_posts (virality_tier);

-- MySQL note: use DATETIME instead of TIMESTAMP if you need dates beyond 2038.
-- PostgreSQL note: BOOLEAN and DECIMAL types are native as written.
