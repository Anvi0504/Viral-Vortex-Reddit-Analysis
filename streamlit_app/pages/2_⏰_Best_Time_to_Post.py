import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data_loader import load_posts, apply_filters
from utils.sidebar import render_sidebar

st.set_page_config(page_title="Best Time to Post — Viral Vortex", page_icon="⏰", layout="wide")

filters = render_sidebar()
df = apply_filters(load_posts(), filters["subreddits"], filters["topics"],
                    filters["date_range"], filters["day_periods"])

st.title("⏰ Best Time to Post")
st.caption("Hour-by-hour, day-period, and day-of-week engagement patterns.")

if df.empty:
    st.warning("No posts match the current filters.")
    st.stop()

st.divider()

# ---- Hour of day heatmap-style bar ----
st.subheader("Engagement by Hour of Day (UTC)")
hourly = df.groupby("posting_hour")["engagement_score"].agg(["mean", "count"]).reindex(range(24)).reset_index()
hourly.columns = ["hour", "avg_engagement", "post_count"]
fig = px.bar(hourly, x="hour", y="avg_engagement", color="avg_engagement",
             color_continuous_scale=["#8B7CFF", "#FF3D71", "#FF8A3D"],
             hover_data={"post_count": True})
fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False,
                   plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#EDEEF7",
                   xaxis=dict(dtick=1, title="Hour (UTC)"), yaxis_title="Avg Engagement Score")
st.plotly_chart(fig, use_container_width=True)

st.divider()

c1, c2 = st.columns(2)

with c1:
    st.subheader("Day Period Ranking")
    dp_order = ["Evening (17-21)", "Afternoon (12-16)", "Night (22-4)", "Morning (5-11)"]
    dp_stats = df.groupby("day_period")["engagement_score"].mean().reindex(
        [d for d in dp_order if d in df["day_period"].unique()]).reset_index()
    fig2 = px.pie(dp_stats, names="day_period", values="engagement_score", hole=0.5,
                  color_discrete_sequence=["#FF3D71", "#FF8A3D", "#8B7CFF", "#2DD4BF"])
    fig2.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10),
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#EDEEF7")
    st.plotly_chart(fig2, use_container_width=True)

with c2:
    st.subheader("Day of Week")
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_stats = df.groupby("posting_day_of_week")["engagement_score"].mean().reindex(dow_order).reset_index()
    dow_stats.columns = ["day", "avg_engagement"]
    fig3 = px.bar(dow_stats, x="day", y="avg_engagement", color_discrete_sequence=["#8B7CFF"])
    fig3.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10),
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                        font_color="#EDEEF7", xaxis_title="", yaxis_title="Avg Engagement")
    st.plotly_chart(fig3, use_container_width=True)

st.divider()

# ---- Hour x Day-of-week heatmap ----
st.subheader("Hour × Day-of-Week Heatmap")
dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
pivot = df.pivot_table(index="posting_day_of_week", columns="posting_hour",
                        values="engagement_score", aggfunc="mean").reindex(dow_order)
fig4 = px.imshow(pivot, color_continuous_scale=["#12152A", "#8B7CFF", "#FF3D71", "#FF8A3D"],
                  aspect="auto", labels=dict(x="Hour (UTC)", y="", color="Avg Engagement"))
fig4.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10),
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#EDEEF7")
st.plotly_chart(fig4, use_container_width=True)

best_hour = int(hourly.loc[hourly["avg_engagement"].idxmax(), "hour"])
best_dow = dow_stats.loc[dow_stats["avg_engagement"].idxmax(), "day"]
st.success(f"**Recommendation:** publish around **{best_hour}:00 UTC** on **{best_dow}** for peak engagement "
           f"in the currently filtered data.")
