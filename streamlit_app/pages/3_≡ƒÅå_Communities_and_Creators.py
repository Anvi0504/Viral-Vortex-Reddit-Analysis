import streamlit as st
import plotly.express as px

from utils.data_loader import load_posts, apply_filters
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Communities & Creators — Viral Vortex", page_icon="🏆", layout="wide")

filters = render_sidebar()
df = apply_filters(load_posts(), filters["subreddits"], filters["topics"],
                    filters["date_range"], filters["day_periods"])

st.title("🏆 Communities & Creators")
st.caption("Which subreddits and authors consistently perform best.")

if df.empty:
    st.warning("No posts match the current filters.")
    st.stop()

st.divider()

st.subheader("Community Leaderboard")
sub_stats = (df.groupby("subreddit")
             .agg(post_count=("post_id", "count"),
                  avg_engagement=("engagement_score", "mean"),
                  avg_upvotes=("upvotes", "mean"),
                  avg_comments=("num_comments", "mean"),
                  avg_upvote_ratio=("upvote_ratio", "mean"))
             .round(1).sort_values("avg_engagement", ascending=False).reset_index())

fig = px.bar(sub_stats, x="subreddit", y="avg_engagement", color="avg_engagement",
             color_continuous_scale=["#8B7CFF", "#FF3D71", "#FF8A3D"],
             hover_data=["post_count", "avg_upvotes", "avg_comments"])
fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False,
                   plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                   font_color="#EDEEF7", xaxis_title="", yaxis_title="Avg Engagement Score",
                   xaxis_tickangle=-30)
st.plotly_chart(fig, use_container_width=True)

with st.expander("View full community table"):
    st.dataframe(sub_stats.rename(columns={
        "subreddit": "Subreddit", "post_count": "Posts", "avg_engagement": "Avg Engagement",
        "avg_upvotes": "Avg Upvotes", "avg_comments": "Avg Comments", "avg_upvote_ratio": "Avg Upvote Ratio"
    }), use_container_width=True, hide_index=True)

st.divider()

st.subheader("Top Creators")
min_posts = st.slider("Minimum posts to qualify (filters out one-hit outliers)", 1, 10, 3)

author_stats = (df[df["author"] != "[deleted]"]
                 .groupby("author")
                 .agg(post_count=("post_id", "count"),
                      avg_engagement=("engagement_score", "mean"),
                      total_upvotes=("upvotes", "sum"))
                 .round(1))
author_stats = author_stats[author_stats["post_count"] >= min_posts]
author_stats = author_stats.sort_values("avg_engagement", ascending=False).head(20).reset_index()

if author_stats.empty:
    st.info("No creators meet that minimum post count in the current filter selection.")
else:
    fig2 = px.bar(author_stats.sort_values("avg_engagement"), x="avg_engagement", y="author",
                  orientation="h", color_discrete_sequence=["#2DD4BF"],
                  hover_data=["post_count", "total_upvotes"])
    fig2.update_layout(height=500, margin=dict(l=10, r=10, t=10, b=10),
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                        font_color="#EDEEF7", xaxis_title="Avg Engagement Score", yaxis_title="")
    st.plotly_chart(fig2, use_container_width=True)
