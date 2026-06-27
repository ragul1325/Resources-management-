"""
eda.py
------
Exploratory Data Analysis helpers – pure computation, no Streamlit calls.
"""

import pandas as pd
from data_loader import WORKER_COLS


# ------------------------------------------------------------------
# State-level summaries
# ------------------------------------------------------------------

def state_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Total main + marginal workers per state."""
    grp = df.groupby("State_Name").agg(
        Main_Workers=(WORKER_COLS["main_persons"], "sum"),
        Marginal_Workers=(WORKER_COLS["marginal_persons"], "sum"),
        Main_Males=(WORKER_COLS["main_males"], "sum"),
        Main_Females=(WORKER_COLS["main_females"], "sum"),
        Rural_Workers=(WORKER_COLS["main_rural"], "sum"),
        Urban_Workers=(WORKER_COLS["main_urban"], "sum"),
    ).reset_index()
    grp["Total_Workers"] = grp["Main_Workers"] + grp["Marginal_Workers"]
    grp["Female_Pct"] = (grp["Main_Females"] / grp["Main_Workers"] * 100).round(2)
    return grp.sort_values("Total_Workers", ascending=False)


# ------------------------------------------------------------------
# Industry-level summaries
# ------------------------------------------------------------------

def industry_group_summary(df: pd.DataFrame, state: str = "All") -> pd.DataFrame:
    """Worker count by broad industry group, optionally filtered to one state."""
    subset = df if state == "All" else df[df["State_Name"] == state]
    grp = subset.groupby("Industry_Group").agg(
        Total_Workers=("Total_Workers", "sum"),
        Main_Workers=(WORKER_COLS["main_persons"], "sum"),
        Marginal_Workers=(WORKER_COLS["marginal_persons"], "sum"),
        Main_Males=(WORKER_COLS["main_males"], "sum"),
        Main_Females=(WORKER_COLS["main_females"], "sum"),
    ).reset_index()
    return grp.sort_values("Total_Workers", ascending=False)


def top_nic_names(df: pd.DataFrame, state: str = "All", n: int = 15) -> pd.DataFrame:
    """Top N NIC names by total workers."""
    subset = df if state == "All" else df[df["State_Name"] == state]
    grp = subset.groupby("NIC Name").agg(
        Total_Workers=("Total_Workers", "sum"),
        Industry_Group=("Industry_Group", "first"),
    ).reset_index()
    return grp.nlargest(n, "Total_Workers")


# ------------------------------------------------------------------
# Gender analysis
# ------------------------------------------------------------------

def gender_by_state(df: pd.DataFrame) -> pd.DataFrame:
    grp = df.groupby("State_Name").agg(
        Males=(WORKER_COLS["main_males"], "sum"),
        Females=(WORKER_COLS["main_females"], "sum"),
    ).reset_index()
    grp["Total"] = grp["Males"] + grp["Females"]
    grp["Female_Pct"] = (grp["Females"] / grp["Total"] * 100).round(2)
    return grp.sort_values("Female_Pct", ascending=False)


# ------------------------------------------------------------------
# Rural vs Urban
# ------------------------------------------------------------------

def rural_urban_by_state(df: pd.DataFrame) -> pd.DataFrame:
    grp = df.groupby("State_Name").agg(
        Rural=(WORKER_COLS["main_rural"], "sum"),
        Urban=(WORKER_COLS["main_urban"], "sum"),
    ).reset_index()
    grp["Total"] = grp["Rural"] + grp["Urban"]
    grp["Rural_Pct"] = (grp["Rural"] / grp["Total"] * 100).round(2)
    return grp


# ------------------------------------------------------------------
# Key facts (scalar KPIs for the dashboard header)
# ------------------------------------------------------------------

def key_facts(df: pd.DataFrame) -> dict:
    total_main = int(df[WORKER_COLS["main_persons"]].sum())
    total_marginal = int(df[WORKER_COLS["marginal_persons"]].sum())
    total_female = int(df[WORKER_COLS["main_females"]].sum())
    total_male = int(df[WORKER_COLS["main_males"]].sum())
    total_rural = int(df[WORKER_COLS["main_rural"]].sum())
    total_urban = int(df[WORKER_COLS["main_urban"]].sum())
    states = df["State_Name"].nunique()
    industries = df["Industry_Group"].nunique()

    return {
        "Total Main Workers": total_main,
        "Total Marginal Workers": total_marginal,
        "Total Male (Main)": total_male,
        "Total Female (Main)": total_female,
        "Rural Workers": total_rural,
        "Urban Workers": total_urban,
        "States Covered": states,
        "Industry Groups": industries,
    }
