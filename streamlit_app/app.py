"""
Viral Vortex — Streamlit Dashboard
Main entry point. Run with: streamlit run app.py
"""

import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data_loader import load_posts, apply_filters, format_number
from utils.sidebar import render_sidebar

st.set_page_config(
    page_title="Viral Vortex — Overview",
    page_icon="🌀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---- Custom CSS to reinforce the brand beyond what config.toml covers ----
st.markdown("""
<style>
    [data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 700; }
    [data-testid="stMetricLabel"] { font-size: 0.78rem; text-transform: uppercase;
        letter-spacing: 0.04em; color: #9498B3 !important; }
    div[data-testid="stMetric"] { background: #141828; border: 1px solid #262B42;
        border-radius: 12px; padding: 14px 16px; }
    .block-container { padding-top: 2rem; }
    h1, h2, h3 { font-weight: 700 !important; }
</style>
""", unsafe_allow_html=True)

filters = render_sidebar()
df_all = load_posts()
df = apply_filters(df_all, filters["subreddits"], filters["topics"],
                    filters["date_range"], filters["day_periods"])

st.title("🌀 Viral Vortex")
st.caption("What makes a Reddit post go viral — and when to publish it. "
           "Use the filters in the sidebar to slice by subreddit, topic, date, or day period.")

if df.empty:
    st.warning("No posts match the current filters. Try widening your selection.")
    st.stop()

st.divider()

# ---------------- KPI Row ----------------
col1, col2, col3, col4, col5, col6 = st.columns(6)
col1.metric("Total Posts", f"{len(df):,}")
col2.metric("Total Upvotes", format_number(df["upvotes"].sum()))
col3.metric("Avg Comments", f"{df['num_comments'].mean():.1f}")
col4.metric("Communities", df["subreddit"].nunique())
col5.metric("Unique Creators", f"{df['author'].nunique():,}")
col6.metric("AI-Related", f"{100 * df['is_ai_related'].mean():.1f}%")

st.divider()

# ---------------- Row: Best time + Top communities ----------------
c1, c2 = st.columns([3, 2])

with c1:
    st.subheader("⏰ Best Time to Post")
    hourly = df.groupby("posting_hour")["engagement_score"].mean().reindex(range(24)).reset_index()
    hourly.columns = ["hour", "avg_engagement"]
    fig = px.bar(hourly, x="hour", y="avg_engagement",
                 color="avg_engagement", color_continuous_scale=["#8B7CFF", "#FF3D71", "#FF8A3D"])
    fig.update_layout(showlegend=False, coloraxis_showscale=False, height=340,
                       margin=dict(l=10, r=10, t=10, b=10),
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#EDEEF7", xaxis_title="Hour (UTC)", yaxis_title="Avg Engagement")
    st.plotly_chart(fig, use_container_width=True)

    best_hour = int(hourly.loc[hourly["avg_engagement"].idxmax(), "hour"])
    evening = df[df["day_period"] == "Evening (17-21)"]["engagement_score"].mean()
    morning = df[df["day_period"] == "Morning (5-11)"]["engagement_score"].mean()
    uplift = (evening - morning) / morning * 100 if morning else 0
    st.info(f"**Best hour: {best_hour}:00 UTC.** Evening posts (17:00-21:00) outperform "
            f"morning posts by **{uplift:.0f}%** on average in the current selection.")

with c2:
    st.subheader("🏆 Top Communities")
    sub_stats = (df.groupby("subreddit")["engagement_score"].mean()
                 .sort_values(ascending=True).tail(10).reset_index())
    fig2 = px.bar(sub_stats, x="engagement_score", y="subreddit", orientation="h",
                  color_discrete_sequence=["#2DD4BF"])
    fig2.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10),
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                        font_color="#EDEEF7", xaxis_title="Avg Engagement", yaxis_title="")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ---------------- Row: Trending topics + Engagement trend ----------------
c3, c4 = st.columns([2, 3])

with c3:
    st.subheader("📈 Trending Topics")
    topic_stats = (df.groupby("topic_category")
                   .agg(post_count=("post_id", "count"), avg_engagement=("engagement_score", "mean"))
                   .sort_values("avg_engagement", ascending=False).reset_index())
    fig3 = px.bar(topic_stats, x="avg_engagement", y="topic_category", orientation="h",
                  color="avg_engagement", color_continuous_scale=["#8B7CFF", "#FF3D71"])
    fig3.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False,
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                        font_color="#EDEEF7", xaxis_title="Avg Engagement", yaxis_title="",
                        yaxis=dict(categoryorder="total ascending"))
    st.plotly_chart(fig3, use_container_width=True)
    top_topic = topic_stats.iloc[0]
    st.info(f"**{top_topic['topic_category']}** leads engagement "
            f"(avg {top_topic['avg_engagement']:.0f}) across {top_topic['post_count']:,} posts.")

with c4:
    st.subheader("📊 Engagement Trend Over Time")
    weekly = (df.groupby("year_week")
              .agg(avg_engagement=("engagement_score", "mean"),
                   ai_share=("is_ai_related", "mean"))
              .reset_index().sort_values("year_week"))
    weekly["ai_share_pct"] = weekly["ai_share"] * 100

    fig4 = px.line(weekly, x="year_week", y="avg_engagement", markers=True,
                   color_discrete_sequence=["#FF8A3D"])
    fig4.add_scatter(x=weekly["year_week"], y=weekly["ai_share_pct"], mode="lines+markers",
                     name="AI Post Share %", yaxis="y2", line=dict(color="#2DD4BF", dash="dot"))
    fig4.update_layout(
        height=360, margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#EDEEF7",
        xaxis_title="Week", yaxis_title="Avg Engagement",
        yaxis2=dict(title="AI Post Share %", overlaying="y", side="right", range=[0, 100]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        xaxis=dict(tickangle=-60, tickfont=dict(size=9)),
    )
    st.plotly_chart(fig4, use_container_width=True)

st.divider()
st.caption("Use the pages in the sidebar for deeper dives: Trending Topics, Best Time to Post, "
           "Communities & Creators, Keyword Analysis, and Top Posts.")
