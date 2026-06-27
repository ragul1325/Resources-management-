# 🏭 Industrial Human Resource Geo-Visualization

A Streamlit dashboard for exploring the **Census of India 2011 — B-18 NIC Industrial
Classification of Main & Marginal Workers** across Indian states.

---

## Problem Statement

In India, the industrial classification of the workforce is essential to understand the
distribution of the labour force across various sectors. The classification of main workers
and marginal workers, other than cultivators and agricultural labourers, by sex and by
section, division, and class, provides critical insights for policy making and employment
planning.

---

## Tools & Technologies

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| Pandas | Data loading, merging, cleaning |
| Plotly | Interactive charts |
| Streamlit | Dashboard web app |
| NLP (keyword matching) | Industry group classification |

---

## Project Structure

```
industrial_hr_project/
│
├── app.py               # Streamlit dashboard (entry point)
├── data_loader.py       # CSV loading, merging, cleaning, NLP grouping
├── eda.py               # EDA computation helpers
├── visualizations.py    # Plotly chart factories
├── requirements.txt     # Python dependencies
├── README.md
└── data/                # Place all DDW_B18*.csv files here
```

---

## Setup & Execution

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/industrial-hr-geo-viz.git
cd industrial-hr-geo-viz

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Place all CSV files in the data/ folder
mkdir -p data
cp /path/to/DDW_B18*.csv data/

# 5. Run the dashboard
streamlit run app.py
```

The app will open at **http://localhost:8501**

---

## Approach

1. **Data Loading** — All 22 state CSV files are merged into a single dataframe with a
   derived `State_Name` column.
2. **Data Cleaning** — String columns are stripped, numeric columns coerced, blank/total
   summary rows removed.
3. **Feature Engineering** — `Total_Workers`, `Female_Ratio`, `Rural_Ratio` derived
   columns added.
4. **NLP Industry Grouping** — Keyword-based classifier maps raw NIC names to 12 broad
   industry groups (Manufacturing, Retail, Healthcare, etc.).
5. **EDA** — State-level, industry-level, gender, and rural/urban summaries computed.
6. **Visualization** — Interactive Plotly charts embedded in a multi-tab Streamlit app.

---

## EDA Insights

- **West Bengal and Rajasthan** have the highest total worker counts across all datasets.
- **Construction** and **Retail Trade** are the top employment sectors by NIC class.
- **Female participation** is significantly lower (~20%) than male across all states.
- **Kerala and Tamil Nadu** show the highest female worker ratios.
- **Northeastern states** have the highest rural worker percentages; **Delhi and Goa**
  lead in urban worker share.
- **Manufacturing** (tobacco, textiles, wearing apparel) dominates in states like
  Gujarat, Maharashtra and Tamil Nadu.

---

## Dashboard Tabs

| Tab | Content |
|-----|---------|
| 🗺 State Overview | Bar chart & scatter of main vs marginal workers |
| 🏭 Industry Analysis | Group bars, pie chart, top-N NIC industries |
| 👫 Gender Insights | Gender donut, female % by state |
| 🌾 Rural vs Urban | Stacked bar, rural % map |
| 🔬 Deep Dive | Heatmap, gender×industry, raw data table |

---

## Coding Standards

Code follows [PEP 8](https://www.python.org/dev/peps/pep-0008/) with modular design:
each file has a single responsibility (loading, analysis, visualisation, or UI).
