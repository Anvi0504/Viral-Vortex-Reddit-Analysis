import streamlit as st
import plotly.express as px

from utils.data_loader import load_posts, apply_filters
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Trending Topics — Viral Vortex", page_icon="📈", layout="wide")

filters = render_sidebar()
df = apply_filters(load_posts(), filters["subreddits"], filters["topics"],
                    filters["date_range"], filters["day_periods"])

st.title("📈 Trending Topics")
st.caption("Which topics are attracting the most engagement right now — and how they're trending week over week.")

if df.empty:
    st.warning("No posts match the current filters.")
    st.stop()

st.divider()

# ---- Volume vs Engagement ----
topic_stats = (df.groupby("topic_category")
               .agg(post_count=("post_id", "count"),
                    avg_engagement=("engagement_score", "mean"),
                    total_upvotes=("upvotes", "sum"))
               .sort_values("avg_engagement", ascending=False).reset_index())

c1, c2 = st.columns([1, 1])

with c1:
    st.subheader("Post Volume by Topic")
    fig = px.pie(topic_stats, names="topic_category", values="post_count", hole=0.45,
                 color_discrete_sequence=px.colors.sequential.Sunsetdark)
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10),
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#EDEEF7")
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Avg Engagement by Topic")
    fig2 = px.bar(topic_stats.sort_values("avg_engagement"), x="avg_engagement", y="topic_category",
                  orientation="h", color="avg_engagement",
                  color_continuous_scale=["#8B7CFF", "#FF3D71", "#FF8A3D"])
    fig2.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False,
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                        font_color="#EDEEF7", xaxis_title="Avg Engagement Score", yaxis_title="")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ---- Topic growth over time (weekly share) ----
st.subheader("Topic Share Over Time")
weekly_topic = (df.groupby(["year_week", "topic_category"]).size()
                 .reset_index(name="count"))
weekly_totals = df.groupby("year_week").size().reset_index(name="total")
weekly_topic = weekly_topic.merge(weekly_totals, on="year_week")
weekly_topic["share_pct"] = weekly_topic["count"] / weekly_topic["total"] * 100
weekly_topic = weekly_topic.sort_values("year_week")

fig3 = px.area(weekly_topic, x="year_week", y="share_pct", color="topic_category",
               color_discrete_sequence=["#FF3D71", "#FF8A3D", "#2DD4BF", "#8B7CFF",
                                         "#F2C94C", "#4C9AFF", "#EB5757"])
fig3.update_layout(height=420, margin=dict(l=10, r=10, t=10, b=10),
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#EDEEF7",
                    xaxis_title="Week", yaxis_title="Share of Posts (%)",
                    xaxis=dict(tickangle=-60, tickfont=dict(size=9)),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig3, use_container_width=True)

st.divider()

# ---- Data table ----
st.subheader("Topic Summary Table")
display_df = topic_stats.copy()
display_df.columns = ["Topic", "Post Count", "Avg Engagement", "Total Upvotes"]
display_df["Avg Engagement"] = display_df["Avg Engagement"].round(1)
st.dataframe(display_df, use_container_width=True, hide_index=True)
