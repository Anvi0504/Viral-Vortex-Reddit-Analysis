"""
Viral Vortex - Load Data into SQL Database
=============================================
Loads the featured dataset into a SQLite database (viral_vortex.db) so the
project is runnable end-to-end with zero external setup.

The schema and queries in /sql/ are written in standard SQL and are
directly portable to MySQL or PostgreSQL — see the header notes in
01_schema.sql for the couple of type differences.

To use MySQL/Postgres instead: run 01_schema.sql on your server, then
adapt the df.to_sql(...) call below to use a SQLAlchemy engine, e.g.
    from sqlalchemy import create_engine
    engine = create_engine("postgresql://user:pass@localhost/viral_vortex")
    df.to_sql("reddit_posts", engine, if_exists="append", index=False)

Run: python 05_load_to_sql.py
"""

import sqlite3
import pandas as pd

FEATURED_PATH = "../data/featured_reddit_posts.csv"
DB_PATH = "../data/viral_vortex.db"


def main():
    print("Viral Vortex — Load to SQL")
    df = pd.read_csv(FEATURED_PATH, parse_dates=["created_utc", "posting_date"])

    conn = sqlite3.connect(DB_PATH)
    df.to_sql("reddit_posts", conn, if_exists="replace", index=False)

    # Basic indexes (mirrors sql/01_schema.sql)
    cur = conn.cursor()
    for col in ["subreddit", "created_utc", "topic_category", "posting_hour", "virality_tier"]:
        cur.execute(f"CREATE INDEX IF NOT EXISTS idx_posts_{col} ON reddit_posts ({col});")
    conn.commit()

    count = cur.execute("SELECT COUNT(*) FROM reddit_posts;").fetchone()[0]
    print(f"Loaded {count} rows into {DB_PATH} (table: reddit_posts)")
    conn.close()


if __name__ == "__main__":
    main()
