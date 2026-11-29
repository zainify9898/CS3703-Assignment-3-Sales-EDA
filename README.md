# Sales Data Exploratory Analysis — Sample Superstore

**CS3703 Artificial Intelligence (BS AI) — Riphah International University, Sahiwal Campus**
**Assignment No. 3 · 10 marks · CLO 3 (Apply), CLO 4 (Analyze)**

Business question: **where does this retailer actually make money — and where does it lose it?**

## What's in this folder

| File / folder | What it is |
|---|---|
| `Sales_EDA_Assignment3.ipynb` | The analysis notebook — inspection, cleaning, summary statistics, all 10 charts, 3 insights, the outlier investigation, 2 recommendations, limitations and reflection. Chart images and computed outputs are embedded, so it reads fully without re-running. |
| `Sales_EDA_Business_Report.pdf` | The business report (7 pages) — key question, data prep notes, charts, 3 insights, 2 recommendations, limitations. Same numbers as the notebook. |
| `analysis.py` | The full analysis script. Re-running it reproduces every number and every chart in the notebook and the report. |
| `build_notebook.py`, `build_report.py` | Scripts that build the notebook and the PDF from the verified analysis output. |
| `data/superstore_raw.csv` | The dataset as downloaded (9,994 rows × 21 columns). |
| `data/superstore_cleaned.csv` | Cleaned dataset (9,994 rows × 26 columns — 21 original + 5 derived). |
| `data/cleaning_notes.md` | Cleaning record: what was checked, what was fixed, what was added. |
| `charts/` | All 10 charts as PNG files (trends, comparisons, distributions, relationships). |

## Dataset

Sample Superstore (Kaggle "Superstore Dataset Final"), downloaded from the public mirror:
`https://raw.githubusercontent.com/dheerajsk26/AWS_Superstore_DataEngineering_Project/main/Sample%20-%20Superstore.csv`
— 9,994 order lines, 3 Jan 2014 – 30 Dec 2017, United States only. Verified on download:
0 missing values, 0 duplicate rows. (Public mirrors can differ slightly in row count or
columns; this copy matches the standard 9,994-row / 21-column version.)

## Headline findings (all computed from the data)

- **Total sales $2,297,200.86, total profit $286,397.02, overall margin 12.47%.**
- **1,871 of 9,994 order lines (18.7%) lose money** — $156,131.29 lost in total.
- **Discounts:** margin is +29.51% at 0% discount, turns negative above ~20–30%, and
  every line at 41%+ discount loses money.
- **Furniture** is 2nd by sales ($741,999.80) but earns only $18,451.27 (2.49% margin);
  **Tables alone lost $17,725.48**. Technology earns the most ($145,454.95, 17.40%).
- **Q4 (Oct–Dec) is 38.2% of sales**; November averages $88,115/month vs February $14,938.
- **Outlier:** one Cubify 3D-printer line (70% discount) lost $6,599.98 — a real pricing
  pattern, not a data error (the same product lost $8,879.97 across 3 lines).

## How to run the notebook

```bash
# 1. Create a virtual environment and install the dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install pandas==2.1.4 numpy==1.26.4 matplotlib==3.6.3 seaborn==0.13.2 nbformat jupyter

# 2. Re-run the analysis (recomputes every number and chart)
python3 analysis.py

# 3. Open the notebook
jupyter notebook Sales_EDA_Assignment3.ipynb
```

Notes:
- The notebook was built with `nbformat` on a machine without a Jupyter kernel, so its
  outputs (numbers and charts) are embedded from the verified run of `analysis.py`.
  Re-running the notebook in Jupyter reproduces them.
- `analysis.py` reads `data/superstore_raw.csv` and writes `data/superstore_cleaned.csv`
  plus all charts into `charts/`.
- To rebuild the PDF you need ReportLab (`pip install reportlab`), then run
  `python3 build_report.py`. To rebuild the notebook, run `python3 build_notebook.py`.

## GitHub submission

This assignment is submitted in soft form on **GitHub** (deadline **6 December 2026**).
Upload this whole folder to a repository (e.g. `CS3703-Assignment-3-Sales-EDA`) and
submit the repository link as instructed. Do not upload any `.venv` folder.
