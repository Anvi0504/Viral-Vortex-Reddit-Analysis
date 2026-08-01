import re
from collections import Counter

import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data_loader import load_posts, apply_filters
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Keyword Analysis — Viral Vortex", page_icon="🔑", layout="wide")

filters = render_sidebar()
df = apply_filters(load_posts(), filters["subreddits"], filters["topics"],
                    filters["date_range"], filters["day_periods"])

st.title("🔑 Keyword Analysis")
st.caption("Which words show up disproportionately often in high-performing post titles.")

if df.empty:
    st.warning("No posts match the current filters.")
    st.stop()

st.divider()

STOPWORDS = set("""a an the is are was were be been being to of in on for with and or
but if this that these those it its as at by from your you i we our us just how why
what who which not no new best top vs how's don't can can't will would should""".split())


@st.cache_data
def keyword_frequency(titles: tuple, top_n=25):
    words = Counter()
    for title in titles:
        tokens = re.findall(r"[a-zA-Z']+", str(title).lower())
        for t in tokens:
            if t not in STOPWORDS and len(t) > 2:
                words[t] += 1
    return words.most_common(top_n)


tier_options = ["Viral (top 5%)", "High (top 20%)", "Medium (top 50%)", "Low"]
selected_tiers = st.multiselect(
    "Analyze keywords from posts in these virality tiers:",
    options=tier_options, default=["Viral (top 5%)", "High (top 20%)"],
)

subset = df[df["virality_tier"].isin(selected_tiers)] if selected_tiers else df

if subset.empty:
    st.info("No posts in the selected virality tier(s) for the current filters.")
else:
    top_keywords = keyword_frequency(tuple(subset["title"].tolist()))
    kw_df = pd.DataFrame(top_keywords, columns=["keyword", "frequency"])

    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader(f"Top Keywords ({len(subset):,} posts analyzed)")
        fig = px.bar(kw_df.sort_values("frequency"), x="frequency", y="keyword", orientation="h",
                     color="frequency", color_continuous_scale=["#8B7CFF", "#FF3D71", "#FF8A3D"])
        fig.update_layout(height=560, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False,
                           plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#EDEEF7", xaxis_title="Frequency", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Title Length vs Engagement")
        def bucket(n):
            if n <= 6:
                return "Short (≤6 words)"
            elif n <= 12:
                return "Medium (7-12 words)"
            return "Long (13+ words)"
        df_bucket = df.copy()
        df_bucket["title_bucket"] = df_bucket["title_word_count"].apply(bucket)
        title_stats = (df_bucket.groupby("title_bucket")["engagement_score"].mean()
                        .reindex(["Short (≤6 words)", "Medium (7-12 words)", "Long (13+ words)"])
                        .reset_index())
        title_stats.columns = ["bucket", "avg_engagement"]
        fig2 = px.bar(title_stats, x="bucket", y="avg_engagement", color_discrete_sequence=["#F2C94C"])
        fig2.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10),
                            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                            font_color="#EDEEF7", xaxis_title="", yaxis_title="Avg Engagement")
        st.plotly_chart(fig2, use_container_width=True)

        st.subheader("Content Type")
        content_stats = df.groupby("content_type")["engagement_score"].mean().reset_index()
        fig3 = px.bar(content_stats, x="content_type", y="engagement_score",
                      color_discrete_sequence=["#4C9AFF"])
        fig3.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10),
                            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                            font_color="#EDEEF7", xaxis_title="", yaxis_title="Avg Engagement")
        st.plotly_chart(fig3, use_container_width=True)

    with st.expander("View keyword frequency table"):
        st.dataframe(kw_df, use_container_width=True, hide_index=True)
