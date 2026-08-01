import streamlit as st
import plotly.express as px

from utils.data_loader import load_posts, apply_filters
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Top Posts — Viral Vortex", page_icon="📊", layout="wide")

filters = render_sidebar()
df = apply_filters(load_posts(), filters["subreddits"], filters["topics"],
                    filters["date_range"], filters["day_periods"])

st.title("📊 Top Performing Posts")
st.caption("Which individual posts received the highest engagement — sortable and searchable.")

if df.empty:
    st.warning("No posts match the current filters.")
    st.stop()

st.divider()

c1, c2, c3 = st.columns(3)
with c1:
    search = st.text_input("🔍 Search titles", placeholder="e.g. ChatGPT, breakthrough...")
with c2:
    n_results = st.slider("Number of posts to show", 10, 200, 50, step=10)
with c3:
    sort_col = st.selectbox("Sort by", ["engagement_score", "upvotes", "num_comments"], index=0)

filtered = df.copy()
if search:
    filtered = filtered[filtered["title"].str.contains(search, case=False, na=False)]

top = filtered.sort_values(sort_col, ascending=False).head(n_results)

st.subheader(f"Showing top {len(top)} posts" + (f" matching '{search}'" if search else ""))

display_cols = ["title", "subreddit", "author", "topic_category", "upvotes",
                 "num_comments", "engagement_score", "virality_tier", "posting_date"]
display = top[display_cols].copy()
display.columns = ["Title", "Subreddit", "Author", "Topic", "Upvotes", "Comments",
                    "Engagement", "Tier", "Date"]
display["Engagement"] = display["Engagement"].round(0).astype(int)
display["Date"] = display["Date"].astype(str)

st.dataframe(
    display, use_container_width=True, hide_index=True, height=560,
    column_config={
        "Title": st.column_config.TextColumn(width="large"),
        "Engagement": st.column_config.ProgressColumn(
            "Engagement", min_value=0, max_value=int(display["Engagement"].max() or 1), format="%d"
        ),
    },
)

st.divider()

st.subheader("Virality Tier Breakdown (current selection)")
tier_order = ["Low", "Medium (top 50%)", "High (top 20%)", "Viral (top 5%)"]
tier_counts = df["virality_tier"].value_counts().reindex(tier_order).reset_index()
tier_counts.columns = ["tier", "count"]
fig = px.bar(tier_counts, x="tier", y="count", color="tier",
             color_discrete_sequence=["#5D6180", "#8B7CFF", "#FF8A3D", "#FF3D71"])
fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), showlegend=False,
                   plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                   font_color="#EDEEF7", xaxis_title="", yaxis_title="Post Count")
st.plotly_chart(fig, use_container_width=True)

viral_share = df[df["virality_tier"] == "Viral (top 5%)"]["upvotes"].sum() / df["upvotes"].sum() * 100
st.info(f"The top 5% ('Viral') tier accounts for **{viral_share:.1f}%** of total upvotes in the "
        f"current selection — engagement is concentrated, not evenly spread.")
