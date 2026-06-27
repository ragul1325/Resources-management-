"""
visualizations.py
-----------------
Plotly chart factories consumed by the Streamlit app.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

PALETTE = px.colors.qualitative.Bold


# ------------------------------------------------------------------
# Bar charts
# ------------------------------------------------------------------

def bar_state_workers(state_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        state_df,
        x="State_Name",
        y=["Main_Workers", "Marginal_Workers"],
        title="Main vs Marginal Workers by State",
        labels={"value": "Workers", "State_Name": "State", "variable": "Category"},
        color_discrete_sequence=[PALETTE[0], PALETTE[1]],
        barmode="group",
    )
    fig.update_layout(xaxis_tickangle=-40, legend_title_text="Worker Type")
    return fig


def bar_industry_groups(ind_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        ind_df,
        x="Industry_Group",
        y="Total_Workers",
        color="Industry_Group",
        title="Total Workers by Industry Group",
        labels={"Total_Workers": "Workers", "Industry_Group": "Industry"},
        color_discrete_sequence=PALETTE,
    )
    fig.update_layout(xaxis_tickangle=-40, showlegend=False)
    return fig


def bar_top_nic(nic_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        nic_df.sort_values("Total_Workers"),
        x="Total_Workers",
        y="NIC Name",
        orientation="h",
        color="Industry_Group",
        title="Top 15 Industries by Worker Count",
        labels={"Total_Workers": "Workers", "NIC Name": "Industry"},
        color_discrete_sequence=PALETTE,
    )
    fig.update_layout(yaxis_tickfont_size=11, height=520)
    return fig


# ------------------------------------------------------------------
# Pie / donut charts
# ------------------------------------------------------------------

def pie_gender(facts: dict) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            labels=["Male", "Female"],
            values=[facts["Total Male (Main)"], facts["Total Female (Main)"]],
            hole=0.45,
            marker_colors=[PALETTE[0], PALETTE[3]],
        )
    )
    fig.update_layout(title="Gender Distribution – Main Workers")
    return fig


def pie_rural_urban(facts: dict) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            labels=["Rural", "Urban"],
            values=[facts["Rural Workers"], facts["Urban Workers"]],
            hole=0.45,
            marker_colors=[PALETTE[2], PALETTE[4]],
        )
    )
    fig.update_layout(title="Rural vs Urban – Main Workers")
    return fig


def pie_industry_groups(ind_df: pd.DataFrame) -> go.Figure:
    fig = px.pie(
        ind_df,
        names="Industry_Group",
        values="Total_Workers",
        title="Industry Group Share of Total Workers",
        hole=0.35,
        color_discrete_sequence=PALETTE,
    )
    return fig


# ------------------------------------------------------------------
# Gender comparison
# ------------------------------------------------------------------

def bar_gender_by_state(gender_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        gender_df,
        x="State_Name",
        y=["Males", "Females"],
        title="Male vs Female Workers by State",
        labels={"value": "Workers", "State_Name": "State", "variable": "Gender"},
        barmode="group",
        color_discrete_sequence=[PALETTE[0], PALETTE[3]],
    )
    fig.update_layout(xaxis_tickangle=-40)
    return fig


def bar_female_pct(gender_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        gender_df,
        x="State_Name",
        y="Female_Pct",
        title="Female Worker Percentage by State",
        labels={"Female_Pct": "Female %", "State_Name": "State"},
        color="Female_Pct",
        color_continuous_scale="RdYlGn",
    )
    fig.update_layout(xaxis_tickangle=-40)
    return fig


# ------------------------------------------------------------------
# Rural vs Urban
# ------------------------------------------------------------------

def bar_rural_urban(ru_df: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        ru_df,
        x="State_Name",
        y=["Rural", "Urban"],
        title="Rural vs Urban Workers by State",
        labels={"value": "Workers", "State_Name": "State", "variable": "Area"},
        barmode="stack",
        color_discrete_sequence=[PALETTE[2], PALETTE[4]],
    )
    fig.update_layout(xaxis_tickangle=-40)
    return fig


# ------------------------------------------------------------------
# Heatmap – industry vs state
# ------------------------------------------------------------------

def heatmap_industry_state(df: pd.DataFrame) -> go.Figure:
    pivot = (
        df.groupby(["State_Name", "Industry_Group"])["Total_Workers"]
        .sum()
        .unstack(fill_value=0)
    )
    fig = px.imshow(
        pivot,
        aspect="auto",
        color_continuous_scale="Blues",
        title="Worker Heatmap: Industry × State",
        labels={"color": "Workers"},
    )
    fig.update_layout(height=500)
    return fig


# ------------------------------------------------------------------
# Scatter – main vs marginal workers per state
# ------------------------------------------------------------------

def scatter_main_vs_marginal(state_df: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        state_df,
        x="Main_Workers",
        y="Marginal_Workers",
        size="Total_Workers",
        color="State_Name",
        hover_name="State_Name",
        title="Main vs Marginal Workers (bubble = total size)",
        labels={"Main_Workers": "Main Workers", "Marginal_Workers": "Marginal Workers"},
        color_discrete_sequence=PALETTE,
    )
    return fig
