"""
Prg4AI — Assignment 3: Sales Data Exploratory Analysis (Sample Superstore).
Step 1: run the full analysis on the REAL dataset, save every chart as a PNG
and print every number. The notebook and the PDF report are built from these
verified outputs — no figure is invented.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150,
    "font.size": 10, "axes.titlesize": 12, "axes.labelsize": 10,
    "axes.edgecolor": "#555555",
})
PAL = {"tech": "#1f77b4", "furn": "#d62728", "off": "#2ca02c",
       "pos": "#2ca02c", "neg": "#d62728", "main": "#1f77b4",
       "accent": "#ff7f0e", "grey": "#7f7f7f"}
CAT_COLOR = {"Technology": "#1f77b4", "Furniture": "#d62728", "Office Supplies": "#2ca02c"}

# ------------------------------------------------------------------ load
raw = pd.read_csv(os.path.join(DATA, "superstore_raw.csv"), encoding="latin-1")
print("RAW SHAPE:", raw.shape)
print("RAW COLUMNS:", list(raw.columns))
print("RAW MISSING (total):", int(raw.isna().sum().sum()))
print("RAW EXACT DUPLICATE ROWS:", int(raw.duplicated().sum()))
print("RAW DUPLICATE Row IDs:", int(raw.duplicated(subset=["Row ID"]).sum()))
print("RAW DUPLICATE Order IDs (order lines, expected):",
      int(raw.duplicated(subset=["Order ID"]).sum()))

# ------------------------------------------------------------------ clean
df = raw.copy()
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y", errors="coerce")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y", errors="coerce")
print("UNPARSEABLE Order Dates:", int(df["Order Date"].isna().sum()))
print("UNPARSEABLE Ship Dates:", int(df["Ship Date"].isna().sum()))
print("SHIP DATE BEFORE ORDER DATE:", int((df["Ship Date"] < df["Order Date"]).sum()))
print("NEGATIVE Sales rows:", int((df["Sales"] < 0).sum()),
      "| NEGATIVE Quantity rows:", int((df["Quantity"] < 0).sum()),
      "| Discount outside 0-0.8:", int(((df["Discount"] < 0) | (df["Discount"] > 0.8)).sum()))
print("Postal codes < 5 digits (leading zero lost):",
      int(df["Postal Code"].astype(str).str.len().lt(5).sum()))

df = df.drop_duplicates().reset_index(drop=True)  # 0 rows expected
df["Postal Code"] = df["Postal Code"].astype(str).str.zfill(5)
df["Year"] = df["Order Date"].dt.year
df["YearMonth"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
df["Month"] = df["Order Date"].dt.month
df["Ship Delay (days)"] = (df["Ship Date"] - df["Order Date"]).dt.days
df["Profit Margin"] = df["Profit"] / df["Sales"].replace(0, np.nan)

df.to_csv(os.path.join(DATA, "superstore_cleaned.csv"), index=False, encoding="utf-8")
print("CLEANED SHAPE:", df.shape)
print("DATE RANGE:", df["Order Date"].min().date(), "to", df["Order Date"].max().date())
print("UNIQUE Orders:", df["Order ID"].nunique(),
      "| Customers:", df["Customer ID"].nunique(),
      "| Products:", df["Product ID"].nunique(),
      "| Cities:", df["City"].nunique())
print("COUNTRIES:", df["Country"].unique().tolist())

# ------------------------------------------------------- summary statistics
num = ["Sales", "Quantity", "Discount", "Profit"]
print("\n=== SUMMARY STATISTICS ===")
print(df[num].describe().T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]].round(3).to_string())
tot_sales = df["Sales"].sum(); tot_profit = df["Profit"].sum()
print(f"TOTAL Sales: ${tot_sales:,.2f} | TOTAL Profit: ${tot_profit:,.2f} | "
      f"OVERALL Margin: {tot_profit/tot_sales*100:.2f}%")
print(f"LOSS-MAKING order lines (Profit<0): {(df['Profit']<0).sum()} "
      f"({(df['Profit']<0).mean()*100:.1f}%), total loss ${df.loc[df['Profit']<0,'Profit'].sum():,.2f}")
print(f"ZERO-DISCOUNT lines: {(df['Discount']==0).sum()} ({(df['Discount']==0).mean()*100:.1f}%)")

def agg_table(group_col, name):
    t = df.groupby(group_col).agg(
        Lines=("Sales", "size"), Orders=("Order ID", "nunique"),
        Sales=("Sales", "sum"), Profit=("Profit", "sum"),
        Avg_Discount=("Discount", "mean"), Avg_Qty=("Quantity", "mean")).reset_index()
    t["Margin %"] = (t["Profit"] / t["Sales"] * 100).round(2)
    t = t.sort_values("Sales", ascending=False)
    print(f"\n=== BY {name} ===")
    print(t.round(2).to_string(index=False))
    return t

cat_t = agg_table("Category", "CATEGORY")
reg_t = agg_table("Region", "REGION")
seg_t = agg_table("Segment", "SEGMENT")
sub_t = agg_table("Sub-Category", "SUB-CATEGORY")

yr = df.groupby("Year").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"),
                             Lines=("Sales", "size"), Orders=("Order ID", "nunique"))
yr["Margin %"] = (yr["Profit"] / yr["Sales"] * 100).round(2)
yr["Sales YoY %"] = yr["Sales"].pct_change().mul(100).round(1)
yr["Profit YoY %"] = yr["Profit"].pct_change().mul(100).round(1)
print("\n=== BY YEAR ==="); print(yr.round(2).to_string())

# discount bins vs profitability
bins = [0, 0.001, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.81]
labels = ["0%", "1–10%", "11–20%", "21–30%", "31–40%", "41–50%", "51–60%", "61–70%", "71–80%"]
df["Discount Bin"] = pd.cut(df["Discount"], bins=bins, labels=labels, include_lowest=True)
db = df.groupby("Discount Bin", observed=True).agg(
    Lines=("Sales", "size"), Sales=("Sales", "sum"), Profit=("Profit", "sum"),
    Avg_Margin=("Profit Margin", "mean"), Loss_Lines=("Profit", lambda s: (s < 0).sum()))
db["Margin %"] = (db["Profit"] / db["Sales"] * 100).round(2)
db["Loss %"] = (db["Loss_Lines"] / db["Lines"] * 100).round(1)
print("\n=== BY DISCOUNT BIN ==="); print(db.round(2).to_string())

# monthly time series + seasonality
monthly = df.groupby("YearMonth").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"),
                                      Lines=("Sales", "size")).reset_index()
print("\n=== BEST / WORST MONTHS (sales) ===")
print(monthly.nlargest(3, "Sales").to_string(index=False))
print(monthly.nsmallest(3, "Sales").to_string(index=False))
print("BEST month by profit:"); print(monthly.nlargest(1, "Profit").to_string(index=False))
print("WORST month by profit:"); print(monthly.nsmallest(1, "Profit").to_string(index=False))
seas = df.groupby("Month").agg(Avg_Monthly_Sales=("Sales", "sum"))
seas["Avg_Monthly_Sales"] = seas["Avg_Monthly_Sales"] / df["Year"].nunique()
seas["Avg_Monthly_Profit"] = df.groupby("Month")["Profit"].sum() / df["Year"].nunique()
print("\n=== SEASONALITY (avg per calendar month across years) ===")
print(seas.round(0).to_string())
print("\nQ4 (Oct-Dec) share of sales:",
      f"{df[df['Month'].isin([10,11,12])]['Sales'].sum()/tot_sales*100:.1f}%")
print("Q4 share of profit:",
      f"{df[df['Month'].isin([10,11,12])]['Profit'].sum()/tot_profit*100:.1f}%")

# region x category profit (where are losses concentrated?)
rc = df.pivot_table(index="Region", columns="Category", values="Profit",
                    aggfunc="sum").round(0)
print("\n=== PROFIT: REGION x CATEGORY ==="); print(rc.to_string())
rs = df.pivot_table(index="Region", columns="Category", values="Sales", aggfunc="sum").round(0)
print("\n=== SALES: REGION x CATEGORY ==="); print(rs.to_string())

# top / bottom products and states
prod = df.groupby("Product Name").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"),
                                      Lines=("Sales", "size")).sort_values("Profit")
print("\n=== 5 MOST LOSS-MAKING PRODUCTS ==="); print(prod.head(5).round(2).to_string())
print("\n=== 5 MOST PROFITABLE PRODUCTS ==="); print(prod.tail(5).round(2).to_string())
state = df.groupby("State").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Profit")
print("\n=== 5 LOWEST-PROFIT STATES ==="); print(state.head(5).round(2).to_string())
print("\n=== 5 HIGHEST-PROFIT STATES ==="); print(state.tail(5).round(2).to_string())

# ------------------------------------------------------- outlier investigation
worst = df.nsmallest(1, "Profit").iloc[0]
best = df.nlargest(1, "Sales").iloc[0]
print("\n=== MOST NEGATIVE-PROFIT ORDER LINE ===")
print(worst[["Row ID","Order ID","Order Date","Ship Date","Region","Category","Sub-Category",
             "Product Name","Sales","Quantity","Discount","Profit","Profit Margin"]].to_string())
print("\n=== LARGEST-SALES ORDER LINE ===")
print(best[["Row ID","Order ID","Order Date","Ship Date","Region","Category","Sub-Category",
           "Product Name","Sales","Quantity","Discount","Profit","Profit Margin"]].to_string())
print("\nProfit percentiles 1/5/95/99:",
      np.percentile(df["Profit"], [1, 5, 95, 99]).round(2))
print("Sales percentiles 95/99/99.9:",
      np.percentile(df["Sales"], [95, 99, 99.9]).round(2))
print("Lines with |Profit| > $1,000:", int((df["Profit"].abs() > 1000).sum()))
print("Lines with Profit Margin < -50%:", int((df["Profit Margin"] < -0.5).sum()))
print("Median ship delay (days):", int(df["Ship Delay (days)"].median()),
      "| max:", int(df["Ship Delay (days)"].max()))
# same order, other lines? (is the outlier order a one-line order?)
print("Lines in the worst order:", int((df["Order ID"] == worst["Order ID"]).sum()))
print("Tables sub-category: lines", int((df["Sub-Category"]=="Tables").sum()),
      "total profit $", round(df.loc[df["Sub-Category"]=="Tables","Profit"].sum(), 2),
      "| avg discount", round(df.loc[df["Sub-Category"]=="Tables","Discount"].mean(), 3),
      "| lines with discount>=0.5:", int(((df["Sub-Category"]=="Tables") & (df["Discount"]>=0.5)).sum()))

# ============================================================ CHARTS
sns.set_theme(style="whitegrid")

def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, name), bbox_inches="tight")
    plt.close(fig)
    print("chart:", name)

# 1. Monthly sales & profit trend
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(monthly["YearMonth"], monthly["Sales"], color=PAL["main"], lw=2, label="Sales")
ax.set_ylabel("Sales ($)")
ax2 = ax.twinx()
ax2.plot(monthly["YearMonth"], monthly["Profit"], color=PAL["accent"], lw=2, label="Profit")
ax2.set_ylabel("Profit ($)")
ax.set_title("Monthly Sales and Profit, 2014–2017 — both rise, with a sharp Q4 peak each year")
ax.set_xlabel("Month")
ax.grid(True, alpha=0.3)
save(fig, "01_monthly_sales_profit.png")

# 2. Yearly sales & profit
fig, ax = plt.subplots(figsize=(8, 4))
x = np.arange(len(yr)); w = 0.38
ax.bar(x - w/2, yr["Sales"], w, label="Sales", color=PAL["main"])
ax.bar(x + w/2, yr["Profit"], w, label="Profit", color=PAL["accent"])
ax.set_xticks(x); ax.set_xticklabels(yr.index)
ax.set_ylabel("Total ($)")
ax.set_title("Yearly Sales and Profit — sales grew every year; profit dipped in 2015")
for i, v in enumerate(yr["Sales"]):
    ax.text(i - w/2, v + 8000, f"${v/1000:,.0f}k", ha="center", fontsize=8)
save(fig, "02_yearly_sales_profit.png")

# 3. Sales & profit by region
fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.arange(len(reg_t)); w = 0.38
ax.bar(x - w/2, reg_t["Sales"], w, label="Sales", color=PAL["main"])
ax.bar(x + w/2, reg_t["Profit"], w, label="Profit", color=PAL["accent"])
ax.set_xticks(x); ax.set_xticklabels(reg_t["Region"])
ax.set_ylabel("Total ($)")
ax.set_title("Sales and Profit by Region — West leads on both; Central earns the least profit")
save(fig, "03_sales_profit_by_region.png")

# 4. Sales & profit by category
fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.arange(len(cat_t)); w = 0.38
ax.bar(x - w/2, cat_t["Sales"], w, label="Sales",
       color=[CAT_COLOR[c] for c in cat_t["Category"]])
ax.bar(x + w/2, cat_t["Profit"], w, label="Profit", color=PAL["accent"])
ax.set_xticks(x); ax.set_xticklabels(cat_t["Category"])
ax.set_ylabel("Total ($)")
ax.set_title("Sales and Profit by Category — Furniture sells a lot but earns the least")
for i, m in enumerate(cat_t["Margin %"]):
    ax.text(i, cat_t["Profit"].iloc[i] + 6000, f"margin {m:.1f}%", ha="center", fontsize=9)
save(fig, "04_sales_profit_by_category.png")

# 5. Profit by sub-category (sorted, red = loss)
sub_sorted = sub_t.sort_values("Profit")
fig, ax = plt.subplots(figsize=(9, 6))
colors = [PAL["neg"] if v < 0 else PAL["pos"] for v in sub_sorted["Profit"]]
ax.barh(sub_sorted["Sub-Category"], sub_sorted["Profit"], color=colors)
ax.axvline(0, color="black", lw=0.8)
ax.set_xlabel("Total Profit ($)")
ax.set_title("Profit by Sub-Category — Tables, Bookcases and Supplies lose money;\nPhones, Copiers and Accessories earn the most")
save(fig, "05_profit_by_subcategory.png")

# 6. Discount bins vs profit margin
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.bar(db.index.astype(str), db["Margin %"],
       color=[PAL["neg"] if v < 0 else PAL["pos"] for v in db["Margin %"]])
ax.axhline(0, color="black", lw=0.8)
ax.set_ylabel("Profit Margin (%)  [profit ÷ sales]")
ax.set_xlabel("Discount on the order line")
ax.set_title("The more discount, the worse the margin — orders at 50%+ discount lose money")
for i, v in enumerate(db["Margin %"]):
    ax.text(i, v + (1 if v >= 0 else -3), f"{v:.1f}%", ha="center", fontsize=8)
save(fig, "06_discount_vs_margin.png")

# 7. Sales distribution + profit distribution
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].hist(df["Sales"], bins=60, color=PAL["main"], edgecolor="white")
axes[0].set_xscale("log")
axes[0].set_title("Distribution of Sales per line (log scale)")
axes[0].set_xlabel("Sales ($) — log scale")
axes[1].hist(df["Profit"], bins=60, color=PAL["accent"], edgecolor="white")
axes[1].axvline(0, color="red", lw=1.5)
axes[1].set_title("Distribution of Profit per line\n(red line = break-even)")
axes[1].set_xlabel("Profit ($)")
save(fig, "07_distributions.png")

# 8. Seasonality — average sales by calendar month
fig, ax = plt.subplots(figsize=(9, 4.2))
months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
ax.bar(months, seas["Avg_Monthly_Sales"], color=PAL["main"])
ax.set_ylabel("Average Sales per month ($)")
ax.set_title("Seasonality — November and December are by far the biggest months")
for i, v in enumerate(seas["Avg_Monthly_Sales"]):
    ax.text(i, v + 1500, f"${v/1000:,.0f}k", ha="center", fontsize=8)
save(fig, "08_seasonality.png")

# 9. Sales by segment
fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.arange(len(seg_t)); w = 0.38
ax.bar(x - w/2, seg_t["Sales"], w, label="Sales", color=PAL["main"])
ax.bar(x + w/2, seg_t["Profit"], w, label="Profit", color=PAL["accent"])
ax.set_xticks(x); ax.set_xticklabels(seg_t["Segment"])
ax.set_ylabel("Total ($)")
ax.set_title("Sales and Profit by Customer Segment — Consumer dominates; Home Office is smallest")
save(fig, "09_sales_profit_by_segment.png")

# 10. Discount vs profit (scatter, sample for readability)
rng = np.random.default_rng(42)
samp = df.sample(n=2500, random_state=42)
fig, ax = plt.subplots(figsize=(8, 4.5))
sc = ax.scatter(samp["Discount"], samp["Profit"], c=samp["Sales"],
                cmap="viridis", s=12, alpha=0.45)
ax.axhline(0, color="red", lw=1)
ax.set_xlabel("Discount")
ax.set_ylabel("Profit ($)")
ax.set_title("Discount vs Profit (2,500-line sample) — high discounts cluster below zero profit")
cb = plt.colorbar(sc, ax=ax); cb.set_label("Sales ($)")
save(fig, "10_discount_vs_profit_scatter.png")

print("\nALL CHARTS SAVED TO", CHARTS)
print("CLEANED CSV ROWS:", len(df))
