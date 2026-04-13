"""
ACA Benchmark Premium Trends Dashboard
=======================================
A simple Streamlit app showing how ACA benchmark premiums
have changed from 2020 to 2026.

To run:
    pip install streamlit pandas plotly
    streamlit run aca_premiums_dashboard.py

Make sure benchmark_premiums.csv is in the same directory.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="ACA Benchmark Premium Trends",
    page_icon="📊",
    layout="wide",
)

# ── Load & clean data ────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("benchmark_premiums.csv")
    # Drop footer junk rows from the KFF export
    df = df[pd.to_numeric(df["avg_benchmark_premium"], errors="coerce").notna()].copy()
    df["year"] = df["year"].astype(int)
    df["avg_benchmark_premium"] = df["avg_benchmark_premium"].astype(float)
    return df

df = load_data()

# Separate national vs state data
national = df[df["state"] == "United States"].sort_values("year")
states_df = df[df["state"] != "United States"].copy()
state_list = sorted(states_df["state"].unique())

# ── Header ───────────────────────────────────────────────────
st.title("📊 ACA Benchmark Premium Trends (2020–2026)")
st.markdown(
    "Monthly benchmark (second-lowest silver) premium for a 40-year-old, "
    "weighted by county plan selections.  \n"
    "*Source: KFF analysis of Healthcare.gov and state marketplace data.*"
)

st.divider()

# ── Chart 1: National trend ─────────────────────────────────
st.subheader("National Average Benchmark Premium")

fig1 = go.Figure()

fig1.add_trace(go.Scatter(
    x=national["year"],
    y=national["avg_benchmark_premium"],
    mode="lines+markers+text",
    text=["$" + str(int(v)) for v in national["avg_benchmark_premium"]],
    textposition="top center",
    textfont=dict(size=14, color="#1a1a2e"),
    line=dict(color="#0066cc", width=3),
    marker=dict(size=10, color="#0066cc"),
    hovertemplate="<b>%{x}</b><br>$%{y:,.0f}/month<extra></extra>",
))

fig1.update_layout(
    yaxis_title="Monthly Premium ($)",
    xaxis_title="Year",
    yaxis=dict(tickprefix="$", range=[300, 700]),
    xaxis=dict(dtick=1),
    template="plotly_white",
    height=450,
    margin=dict(t=20, b=40),
)

st.plotly_chart(fig1, use_container_width=True)

# Quick callout
pct_change = (
    (national["avg_benchmark_premium"].iloc[-1] - national["avg_benchmark_premium"].iloc[0])
    / national["avg_benchmark_premium"].iloc[0]
    * 100
)
col1, col2, col3 = st.columns(3)
col1.metric("2020 Premium", f"${int(national['avg_benchmark_premium'].iloc[0])}/mo")
col2.metric("2026 Premium", f"${int(national['avg_benchmark_premium'].iloc[-1])}/mo")
col3.metric("Change", f"+{pct_change:.0f}%")

st.divider()

# ── Chart 2: State comparison ────────────────────────────────
st.subheader("Benchmark Premium by State")

selected_states = st.multiselect(
    "Select states to compare:",
    options=state_list,
    default=["California", "Texas", "New York", "Florida"],
    help="Pick one or more states to see their premium trends side by side.",
)

if selected_states:
    filtered = states_df[states_df["state"].isin(selected_states)].sort_values("year")

    fig2 = px.line(
        filtered,
        x="year",
        y="avg_benchmark_premium",
        color="state",
        markers=True,
        labels={
            "avg_benchmark_premium": "Monthly Premium ($)",
            "year": "Year",
            "state": "State",
        },
        hover_data={"avg_benchmark_premium": ":$,.0f"},
    )

    fig2.update_layout(
        yaxis=dict(tickprefix="$"),
        xaxis=dict(dtick=1),
        template="plotly_white",
        height=500,
        margin=dict(t=20, b=40),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
        ),
    )

    st.plotly_chart(fig2, use_container_width=True)

    # State table
    with st.expander("📋 View data table"):
        pivot = filtered.pivot(
            index="state", columns="year", values="avg_benchmark_premium"
        )
        pivot.columns = [str(c) for c in pivot.columns]
        st.dataframe(
            pivot.style.format("${:,.0f}"),
            use_container_width=True,
        )
else:
    st.info("👆 Select at least one state above to see the chart.")

# ── Footer ───────────────────────────────────────────────────
st.divider()
st.caption(
    "Data: KFF analysis of Healthcare.gov, state rate review websites, "
    "state plan finder tools, and state-provided data. "
    "Premiums are the second-lowest cost silver (benchmark) plan for a 40-year-old, "
    "weighted by county plan selections."
)
