"""
data_loader.py
--------------
Handles loading, merging, and preprocessing of Census 2011 B-18 CSV files.
"""

import glob
import os
import re
import pandas as pd


# ------------------------------------------------------------------
# Constants
# ------------------------------------------------------------------
WORKER_COLS = {
    "main_persons": "Main Workers - Total -  Persons",
    "main_males": "Main Workers - Total - Males",
    "main_females": "Main Workers - Total - Females",
    "main_rural": "Main Workers - Rural -  Persons",
    "main_urban": "Main Workers - Urban -  Persons",
    "marginal_persons": "Marginal Workers - Total -  Persons",
    "marginal_males": "Marginal Workers - Total - Males",
    "marginal_females": "Marginal Workers - Total - Females",
    "marginal_rural": "Marginal Workers - Rural -  Persons",
    "marginal_urban": "Marginal Workers - Urban -  Persons",
}

# NLP-based industry grouping keywords
INDUSTRY_GROUPS = {
    "Manufacturing": [
        "manufactur", "production", "fabricat", "assembly", "processing",
        "textile", "wearing apparel", "leather", "wood", "paper", "printing",
        "chemical", "rubber", "plastic", "metal", "machinery", "furniture",
        "tobacco", "food", "beverages", "glass", "cement",
    ],
    "Construction": ["construction", "building", "civil", "infrastructure"],
    "Retail & Trade": ["retail", "wholesale", "trade", "shop", "sale", "market"],
    "Transport": ["transport", "freight", "courier", "pipeline", "railway", "road",
                  "air", "water transport", "postal"],
    "Education": ["education", "school", "college", "university", "teaching", "training"],
    "Healthcare": ["health", "hospital", "medical", "clinic", "pharmacy", "veterinary",
                   "nursing", "dental"],
    "Agriculture & Forestry": ["crop", "animal", "hunting", "fishing", "forestry",
                               "aquaculture", "agriculture"],
    "IT & Finance": ["information", "software", "computer", "telecommunication",
                     "financial", "banking", "insurance", "investment"],
    "Public Administration": ["public administration", "defence", "compulsory social",
                              "government"],
    "Hospitality": ["hotel", "restaurant", "food service", "accommodation", "catering",
                    "beverage service"],
    "Domestic Services": ["household", "domestic", "personal service"],
    "Mining & Utilities": ["mining", "quarrying", "electricity", "gas", "water",
                           "sewerage", "waste"],
    "Other": [],  # catch-all
}


def _state_name_from_path(filepath: str) -> str:
    """Extract human-readable state name from CSV filename."""
    basename = os.path.basename(filepath)
    match = re.search(r"STATE_(.+?)-2011\.csv", basename, re.IGNORECASE)
    if match:
        return match.group(1).replace("_", " ").title()
    return basename


def load_all_csvs(data_dir: str) -> pd.DataFrame:
    """
    Merge all Census B-18 CSV files found in *data_dir*.

    Parameters
    ----------
    data_dir : str
        Directory that contains the CSV files.

    Returns
    -------
    pd.DataFrame
        Merged, cleaned dataframe with an added *State_Name* column.
    """
    pattern = os.path.join(data_dir, "DDW_B18*.csv")
    files = glob.glob(pattern)
    if not files:
        raise FileNotFoundError(f"No CSV files matched pattern: {pattern}")

    frames = []
    for fp in files:
        df = pd.read_csv(fp, encoding="latin1")
        df["State_Name"] = _state_name_from_path(fp)
        frames.append(df)

    merged = pd.concat(frames, ignore_index=True)
    return _clean_dataframe(merged)


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and engineer features on the merged dataframe."""
    # Strip whitespace from string columns
    str_cols = df.select_dtypes(include="object").columns
    df[str_cols] = df[str_cols].apply(lambda s: s.str.strip())

    # Drop rows where NIC Name is blank / Total (summary rows)
    df = df[~df["NIC Name"].isin(["Blank", "Total", ""])].copy()
    df = df[df["NIC Name"].notna()].copy()

    # Numeric columns – coerce to int, fill NA with 0
    num_cols = list(WORKER_COLS.values())
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    # Derived columns
    df["Total_Workers"] = (
        df[WORKER_COLS["main_persons"]] + df[WORKER_COLS["marginal_persons"]]
    )
    df["Female_Ratio"] = (
        (df[WORKER_COLS["main_females"]] + df[WORKER_COLS["marginal_females"]])
        / df["Total_Workers"].replace(0, pd.NA)
    ).round(4)

    df["Rural_Ratio"] = (
        (df[WORKER_COLS["main_rural"]] + df[WORKER_COLS["marginal_rural"]])
        / df["Total_Workers"].replace(0, pd.NA)
    ).round(4)

    # Industry group via NLP keyword matching
    df["Industry_Group"] = df["NIC Name"].apply(_assign_industry_group)

    return df.reset_index(drop=True)


def _assign_industry_group(nic_name: str) -> str:
    """Rule-based NLP classifier to assign NIC names to broad industry groups."""
    nic_lower = str(nic_name).lower()
    for group, keywords in INDUSTRY_GROUPS.items():
        if group == "Other":
            continue
        if any(kw in nic_lower for kw in keywords):
            return group
    return "Other"
