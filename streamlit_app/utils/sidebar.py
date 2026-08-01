"""
Shared sidebar — renders the same filter controls on every page and
returns the selections. Streamlit's session_state keeps the widget
values in sync as the user navigates between pages.
"""

import streamlit as st
from utils.data_loader import load_posts


def _reset_filter_state():
    """
    Callback for the Reset button. Callbacks run BEFORE the script reruns
    and re-instantiates widgets, so it's safe to mutate session_state here —
    doing this mutation inline in the script body (after the widgets are
    already created in the same run) raises a StreamlitAPIException.
    """
    st.session_state["filter_subreddits"] = []
    st.session_state["filter_topics"] = []
    st.session_state["filter_day_periods"] = []


def render_sidebar():
    df = load_posts()

    st.sidebar.markdown(
        "<div style='display:flex;align-items:center;gap:8px;margin-bottom:4px;'>"
        "<span style='font-size:28px;'>🌀</span>"
        "<span style='font-family:sans-serif;font-weight:800;font-size:20px;color:#fff;'>Viral Vortex</span>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.sidebar.caption("Social Media Trend Intelligence")
    st.sidebar.divider()

    st.sidebar.subheader("Filters")

    min_date = df["posting_date"].min().date()
    max_date = df["posting_date"].max().date()
    date_range = st.sidebar.date_input(
        "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date,
        key="filter_date_range",
    )

    subreddits = st.sidebar.multiselect(
        "Subreddit", options=sorted(df["subreddit"].unique()), key="filter_subreddits",
    )

    topics = st.sidebar.multiselect(
        "Topic category", options=sorted(df["topic_category"].unique()), key="filter_topics",
    )

    day_periods = st.sidebar.multiselect(
        "Day period", options=sorted(df["day_period"].unique()), key="filter_day_periods",
    )

    if st.sidebar.button("Reset filters", use_container_width=True, on_click=_reset_filter_state):
        pass

    st.sidebar.divider()
    st.sidebar.caption(
        f"Dataset: {len(df):,} posts · {df['subreddit'].nunique()} subreddits · "
        f"{df['posting_date'].min():%b %Y} – {df['posting_date'].max():%b %Y}"
    )

    return {
        "subreddits": subreddits,
        "topics": topics,
        "date_range": date_range,
        "day_periods": day_periods,
    }
