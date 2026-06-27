"""
app.py
------
Streamlit dashboard – Industrial Human Resource Geo-Visualization
Census of India 2011, B-18 Table (NIC Classification of Workers)

Run with:
    streamlit run app.py
"""

import os
import streamlit as st
import pandas as pd

from data_loader import load_all_csvs
from eda import (
    state_summary,
    industry_group_summary,
    top_nic_names,
    gender_by_state,
    rural_urban_by_state,
    key_facts,
)
from visualizations import (
    bar_state_workers,
    bar_industry_groups,
    bar_top_nic,
    pie_gender,
    pie_rural_urban,
    pie_industry_groups,
    bar_gender_by_state,
    bar_female_pct,
    bar_rural_urban,
    heatmap_industry_state,
    scatter_main_vs_marginal,
)

# ------------------------------------------------------------------
# Page config
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Industrial HR Geo-Visualization",
    page_icon="🏭",
    layout="wide",
)

# ------------------------------------------------------------------
# Data loading (cached)
# ------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


@st.cache_data(show_spinner="Loading & merging Census data …")
def get_data():
    return load_all_csvs(DATA_DIR)


df = get_data()
facts = key_facts(df)
state_df = state_summary(df)
gender_df = gender_by_state(df)
ru_df = rural_urban_by_state(df)

# ------------------------------------------------------------------
# Sidebar – Filters
# ------------------------------------------------------------------
st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/thumb/b/bc/Flag_of_India.png/"
    "320px-Flag_of_India.png",
    use_column_width=True,
)
st.sidebar.title("🔍 Filters")

all_states = ["All"] + sorted(df["State_Name"].unique().tolist())
selected_state = st.sidebar.selectbox("Select State", all_states)

all_groups = ["All"] + sorted(df["Industry_Group"].unique().tolist())
selected_group = st.sidebar.selectbox("Select Industry Group", all_groups)

top_n = st.sidebar.slider("Top N Industries", min_value=5, max_value=30, value=15)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Data Source:** Census of India 2011  \n"
    "B-18 NIC Classification of Workers  \n"
    "Office of the Registrar General, India"
)

# ------------------------------------------------------------------
# Filtered data for state/group specific charts
# ------------------------------------------------------------------
filtered_df = df.copy()
if selected_state != "All":
    filtered_df = filtered_df[filtered_df["State_Name"] == selected_state]
if selected_group != "All":
    filtered_df = filtered_df[filtered_df["Industry_Group"] == selected_group]

ind_df = industry_group_summary(df, state=selected_state)
nic_df = top_nic_names(df, state=selected_state, n=top_n)

# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
st.title("🏭 Industrial Human Resource Geo-Visualization")
st.markdown(
    "**Census of India 2011** — Industrial Classification of Main & Marginal Workers "
    "by Sex, Section, Division and Class (NIC-2008)"
)

# ------------------------------------------------------------------
# KPI Cards
# ------------------------------------------------------------------
st.subheader("📊 Key Facts & Figures")

cols = st.columns(4)
kpi_items = [
    ("🧑‍🏭 Total Main Workers", facts["Total Main Workers"]),
    ("📋 Total Marginal Workers", facts["Total Marginal Workers"]),
    ("♂ Total Male (Main)", facts["Total Male (Main)"]),
    ("♀ Total Female (Main)", facts["Total Female (Main)"]),
]
for col, (label, value) in zip(cols, kpi_items):
    col.metric(label, f"{value:,}")

cols2 = st.columns(4)
kpi_items2 = [
    ("🌾 Rural Workers", facts["Rural Workers"]),
    ("🏙 Urban Workers", facts["Urban Workers"]),
    ("🗺 States Covered", facts["States Covered"]),
    ("🏷 Industry Groups", facts["Industry Groups"]),
]
for col, (label, value) in zip(cols2, kpi_items2):
    col.metric(label, f"{value:,}" if isinstance(value, int) else value)

st.markdown("---")

# ------------------------------------------------------------------
# Tab layout
# ------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["🗺 State Overview", "🏭 Industry Analysis", "👫 Gender Insights",
     "🌾 Rural vs Urban", "🔬 Deep Dive"]
)

# ---- Tab 1: State Overview ----------------------------------------
with tab1:
    st.subheader("Worker Distribution Across States")

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(bar_state_workers(state_df), use_container_width=True)
    with c2:
        st.plotly_chart(scatter_main_vs_marginal(state_df), use_container_width=True)

    st.dataframe(
        state_df[["State_Name", "Main_Workers", "Marginal_Workers",
                  "Total_Workers", "Female_Pct"]].rename(
            columns={"Female_Pct": "Female %"}
        ),
        use_container_width=True,
        hide_index=True,
    )

# ---- Tab 2: Industry Analysis -------------------------------------
with tab2:
    st.subheader(f"Industry Analysis – {selected_state}")

    c1, c2 = st.columns([1, 1])
    with c1:
        st.plotly_chart(bar_industry_groups(ind_df), use_container_width=True)
    with c2:
        st.plotly_chart(pie_industry_groups(ind_df), use_container_width=True)

    st.plotly_chart(bar_top_nic(nic_df), use_container_width=True)

    st.markdown("#### Detailed NIC Data")
    st.dataframe(nic_df, use_container_width=True, hide_index=True)

# ---- Tab 3: Gender Insights ---------------------------------------
with tab3:
    st.subheader("Gender Distribution of Main Workers")

    c1, c2 = st.columns([1, 2])
    with c1:
        st.plotly_chart(pie_gender(facts), use_container_width=True)
        st.plotly_chart(pie_rural_urban(facts), use_container_width=True)
    with c2:
        st.plotly_chart(bar_gender_by_state(gender_df), use_container_width=True)
        st.plotly_chart(bar_female_pct(gender_df), use_container_width=True)

    st.markdown("#### EDA Insight")
    st.info(
        "Female participation in the formal workforce is significantly lower than male "
        "across all states. States like Kerala and Tamil Nadu show relatively higher "
        "female worker ratios compared to northern states."
    )

# ---- Tab 4: Rural vs Urban ----------------------------------------
with tab4:
    st.subheader("Rural vs Urban Worker Distribution")
    st.plotly_chart(bar_rural_urban(ru_df), use_container_width=True)

    st.markdown("#### Rural Percentage by State")
    st.plotly_chart(
        __import__("plotly.express", fromlist=["bar"]).bar(
            ru_df.sort_values("Rural_Pct", ascending=False),
            x="State_Name",
            y="Rural_Pct",
            color="Rural_Pct",
            color_continuous_scale="Greens",
            title="Rural Worker % by State",
            labels={"Rural_Pct": "Rural %", "State_Name": "State"},
        ),
        use_container_width=True,
    )

    st.markdown("#### EDA Insight")
    st.info(
        "Northeastern states and Himachal Pradesh show higher rural worker ratios, "
        "consistent with their lower urbanization. Delhi and Goa have the highest "
        "urban worker share."
    )

# ---- Tab 5: Deep Dive ---------------------------------------------
with tab5:
    st.subheader("Industry × State Heatmap")
    st.plotly_chart(heatmap_industry_state(df), use_container_width=True)

    st.markdown("#### Industry Group vs Gender (Filtered)")
    grp_gender = filtered_df.groupby("Industry_Group").agg(
        Males=("Main Workers - Total - Males", "sum"),
        Females=("Main Workers - Total - Females", "sum"),
    ).reset_index()

    fig = __import__("plotly.express", fromlist=["bar"]).bar(
        grp_gender,
        x="Industry_Group",
        y=["Males", "Females"],
        barmode="group",
        title=f"Male vs Female by Industry – {selected_state} / {selected_group}",
        labels={"value": "Workers", "variable": "Gender"},
        color_discrete_sequence=["#1f77b4", "#e377c2"],
    )
    fig.update_layout(xaxis_tickangle=-40)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Raw Filtered Data")
    st.dataframe(
        filtered_df[[
            "State_Name", "NIC Name", "Industry_Group",
            "Main Workers - Total -  Persons",
            "Main Workers - Total - Males",
            "Main Workers - Total - Females",
            "Marginal Workers - Total -  Persons",
            "Total_Workers",
        ]].head(500),
        use_container_width=True,
        hide_index=True,
    )

# ------------------------------------------------------------------
# Footer
# ------------------------------------------------------------------
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:grey;font-size:0.8em;'>"
    "Industrial HR Geo-Visualization · Census of India 2011 · "
    "Built with Streamlit & Plotly"
    "</p>",
    unsafe_allow_html=True,
)
