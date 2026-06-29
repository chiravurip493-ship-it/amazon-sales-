# ============================================================
#   Amazon India – Sales Data Analysis
#   Mini Project | Excel to Python Bootcamp
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

# ── Styling ──────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    "figure.dpi": 150,
    "axes.titlesize": 13,
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
})

# =============================================================
# Q1 – Dataset Loading
# =============================================================
print("=" * 60)
print("Q1 – Loading the Dataset")
print("=" * 60)

df = pd.read_csv("Amazon.csv")

# ── Derived columns ──────────────────────────────────────────
df["OrderDate"] = pd.to_datetime(df["OrderDate"])
df["Year"]      = df["OrderDate"].dt.year
df["Month"]     = df["OrderDate"].dt.to_period("M")
df["MonthNum"]  = df["OrderDate"].dt.month
df["MonthName"] = df["OrderDate"].dt.strftime("%b")

# Proxy Profit = Revenue after discount − cost (70 % of base) − Tax − Shipping
df["Revenue"]   = df["UnitPrice"] * df["Quantity"] * (1 - df["Discount"])
df["Cost"]      = df["UnitPrice"] * df["Quantity"] * 0.70
df["Profit"]    = df["Revenue"] - df["Cost"] - df["Tax"] - df["ShippingCost"]

print("\nFirst 5 records:")
print(df.head().to_string())


# =============================================================
# Q2 – Dataset Overview
# =============================================================
print("\n" + "=" * 60)
print("Q2 – Dataset Overview")
print("=" * 60)

print(f"\nRows    : {df.shape[0]:,}")
print(f"Columns : {df.shape[1]}")

print("\nColumn names:")
print(df.columns.tolist())

print("\nData types:")
print(df.dtypes)

print("\nStatistical summary (numerical columns):")
print(df.describe().round(2).to_string())


# =============================================================
# Q3 – KPI Analysis
# =============================================================
print("\n" + "=" * 60)
print("Q3 – KPI Analysis")
print("=" * 60)

total_sales   = df["TotalAmount"].sum()
total_profit  = df["Profit"].sum()
total_orders  = df["OrderID"].nunique()
avg_sales     = df["TotalAmount"].mean()
avg_profit    = df["Profit"].mean()
max_sales     = df["TotalAmount"].max()
min_sales     = df["TotalAmount"].min()

print(f"\n  Total Sales    : ₹ {total_sales:>15,.2f}")
print(f"  Total Profit   : ₹ {total_profit:>15,.2f}")
print(f"  Total Orders   :   {total_orders:>15,}")
print(f"  Average Sales  : ₹ {avg_sales:>15,.2f}")
print(f"  Average Profit : ₹ {avg_profit:>15,.2f}")
print(f"  Maximum Sales  : ₹ {max_sales:>15,.2f}")
print(f"  Minimum Sales  : ₹ {min_sales:>15,.2f}")


# =============================================================
# Q4 – Sales by State (descending)
# =============================================================
print("\n" + "=" * 60)
print("Q4 – Total Sales by State (Descending)")
print("=" * 60)

sales_by_state = (
    df.groupby("State")["TotalAmount"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
    .rename(columns={"TotalAmount": "Total Sales"})
)
print(sales_by_state.to_string(index=False))


# =============================================================
# Q5 – Sales by Category
# =============================================================
print("\n" + "=" * 60)
print("Q5 – Total Sales by Category")
print("=" * 60)

sales_by_category = (
    df.groupby("Category")["TotalAmount"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
    .rename(columns={"TotalAmount": "Total Sales"})
)
print(sales_by_category.to_string(index=False))


# =============================================================
# Q7 – Sales by Sub-Category  (using Brand as proxy since
#       dataset has no Sub-Category column)
# =============================================================
print("\n" + "=" * 60)
print("Q7 – Total Sales by Brand (Sub-Category proxy)")
print("=" * 60)

sales_by_brand = (
    df.groupby("Brand")["TotalAmount"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
    .rename(columns={"TotalAmount": "Total Sales"})
)
print(sales_by_brand.head(15).to_string(index=False))


# =============================================================
# Q9 – Top 5 Customers by Sales
# =============================================================
print("\n" + "=" * 60)
print("Q9 – Top 5 Customers by Total Sales")
print("=" * 60)

top_customers = (
    df.groupby(["CustomerID", "CustomerName"])["TotalAmount"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
    .rename(columns={"TotalAmount": "Total Sales"})
    .head(5)
)
print(top_customers.to_string(index=False))


# =============================================================
# Q10 – Total Quantity Sold per Product
# =============================================================
print("\n" + "=" * 60)
print("Q10 – Total Quantity Sold per Product (Top 10)")
print("=" * 60)

qty_by_product = (
    df.groupby("ProductName")["Quantity"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
    .rename(columns={"Quantity": "Total Qty Sold"})
    .head(10)
)
print(qty_by_product.to_string(index=False))


# =============================================================
# Q11 – Orders by Payment Mode
# =============================================================
print("\n" + "=" * 60)
print("Q11 – Number of Orders by Payment Mode")
print("=" * 60)

payment_orders = (
    df.groupby("PaymentMethod")["OrderID"]
    .count()
    .sort_values(ascending=False)
    .reset_index()
    .rename(columns={"OrderID": "Number of Orders"})
)
print(payment_orders.to_string(index=False))


# =============================================================
# Q12 – Monthly Sales Trend
# =============================================================
print("\n" + "=" * 60)
print("Q12 – Monthly Sales Trend")
print("=" * 60)

monthly_sales = (
    df.groupby("Month")["TotalAmount"]
    .sum()
    .reset_index()
    .rename(columns={"TotalAmount": "Monthly Sales"})
)
monthly_sales["Month"] = monthly_sales["Month"].astype(str)
print(monthly_sales.to_string(index=False))


# =============================================================
# Q13 – Sales by State × Category
# =============================================================
print("\n" + "=" * 60)
print("Q13 – Sales by State and Category")
print("=" * 60)

state_category_sales = (
    df.groupby(["State", "Category"])["TotalAmount"]
    .sum()
    .reset_index()
    .rename(columns={"TotalAmount": "Total Sales"})
    .sort_values(["State", "Total Sales"], ascending=[True, False])
)
print(state_category_sales.to_string(index=False))


# =============================================================
# Business Questions (BQ1–BQ10)
# =============================================================
print("\n" + "=" * 60)
print("BUSINESS QUESTIONS – Answers")
print("=" * 60)

# BQ1
aov = total_sales / total_orders
print(f"\nBQ1 – Total Sales: ₹{total_sales:,.2f} | "
      f"Total Profit: ₹{total_profit:,.2f} | "
      f"Avg Order Value: ₹{aov:,.2f}")

# BQ2
print(f"\nBQ2 – Highest sales state : {sales_by_state.iloc[0]['State']}  "
      f"(₹{sales_by_state.iloc[0]['Total Sales']:,.2f})")
print(f"       Lowest  sales state : {sales_by_state.iloc[-1]['State']}  "
      f"(₹{sales_by_state.iloc[-1]['Total Sales']:,.2f})")

# BQ3
print(f"\nBQ3 – Top category  : {sales_by_category.iloc[0]['Category']}  "
      f"(₹{sales_by_category.iloc[0]['Total Sales']:,.2f})")

# BQ4 – Top 10 products
top10_products = (
    df.groupby("ProductName")["TotalAmount"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
    .rename(columns={"TotalAmount": "Total Sales"})
)
print("\nBQ4 – Top 10 Products by Sales:")
print(top10_products.to_string(index=False))

# BQ5
print("\nBQ5 – Top 5 Customers:")
print(top_customers.to_string(index=False))

# BQ6
most_preferred = payment_orders.iloc[0]
print(f"\nBQ6 – Most preferred payment mode : "
      f"{most_preferred['PaymentMethod']} "
      f"({most_preferred['Number of Orders']:,} orders)")

# BQ7
monthly_pivot = (
    df.groupby(["Year", "MonthNum", "MonthName"])
    .agg(Sales=("TotalAmount", "sum"), Profit=("Profit", "sum"))
    .reset_index()
    .sort_values("Sales", ascending=False)
)
best = monthly_pivot.iloc[0]
print(f"\nBQ7 – Highest sales month: {best['MonthName']} {int(best['Year'])}  "
      f"(Sales: ₹{best['Sales']:,.2f}, Profit: ₹{best['Profit']:,.2f})")

# BQ8 – High sales, low profit
category_kpi = df.groupby("Category").agg(
    Total_Sales=("TotalAmount", "sum"),
    Total_Profit=("Profit", "sum")
).reset_index()
category_kpi["Profit Margin %"] = (
    category_kpi["Total_Profit"] / category_kpi["Total_Sales"] * 100
).round(2)
low_margin = category_kpi.sort_values("Profit Margin %")
print("\nBQ8 – Categories with High Sales but Low Profit Margin:")
print(low_margin.to_string(index=False))

# BQ9
print(f"\nBQ9 – Lowest sales state needing improvement: "
      f"{sales_by_state.iloc[-1]['State']}")
print("  Strategy suggestions:")
print("  • Run targeted discount campaigns in that state")
print("  • Partner with local logistics providers to reduce shipping cost")
print("  • Increase regional marketing spend and launch state-specific deals")

# BQ10
print("\nBQ10 – Three Actionable Business Recommendations:")
print("  1. Focus on high-margin categories (reduce heavy discounting in "
      "low-margin segments).")
print("  2. Promote UPI/Amazon Pay with cashback offers to reduce "
      "Cash-on-Delivery operational cost.")
print("  3. Launch state-specific flash sales for underperforming states "
      "to drive volume and brand awareness.")


# =============================================================
# Q15 – Bar Chart: Sales by State
# =============================================================
fig, ax = plt.subplots(figsize=(12, 6))
colors = sns.color_palette("Blues_r", len(sales_by_state))
ax.bar(sales_by_state["State"], sales_by_state["Total Sales"], color=colors)
ax.set_title("Q15 – Sales by State", fontweight="bold")
ax.set_xlabel("State")
ax.set_ylabel("Total Sales (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(
    lambda x, _: f"₹{x/1e6:.1f}M"))
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("Q15_Sales_by_State.png")
plt.close()
print("\n✔  Q15 chart saved → Q15_Sales_by_State.png")


# =============================================================
# Q16 – Pie Chart: Category-wise Sales
# =============================================================
fig, ax = plt.subplots(figsize=(8, 8))
explode = [0.03] * len(sales_by_category)
wedges, texts, autotexts = ax.pie(
    sales_by_category["Total Sales"],
    labels=sales_by_category["Category"],
    autopct="%1.1f%%",
    startangle=140,
    explode=explode,
    colors=sns.color_palette("pastel"),
)
for t in autotexts:
    t.set_fontsize(9)
ax.set_title("Q16 – Category-wise Sales Distribution", fontweight="bold")
plt.tight_layout()
plt.savefig("Q16_Category_Sales_Pie.png")
plt.close()
print("✔  Q16 chart saved → Q16_Category_Sales_Pie.png")


# =============================================================
# Q17 – Line Chart: Monthly Sales Trend
# =============================================================
# Aggregate by Year-Month string for a clean x-axis
monthly_trend = (
    df.groupby("Month")["TotalAmount"]
    .sum()
    .reset_index()
)
monthly_trend["Month"] = monthly_trend["Month"].astype(str)
monthly_trend = monthly_trend.sort_values("Month")

fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(monthly_trend["Month"], monthly_trend["TotalAmount"],
        marker="o", linewidth=2, color="#2196F3", markersize=4)
ax.fill_between(monthly_trend["Month"], monthly_trend["TotalAmount"],
                alpha=0.15, color="#2196F3")
ax.set_title("Q17 – Monthly Sales Trend", fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Total Sales (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(
    lambda x, _: f"₹{x/1e6:.1f}M"))
tick_step = max(1, len(monthly_trend) // 12)
ax.set_xticks(range(0, len(monthly_trend), tick_step))
ax.set_xticklabels(
    monthly_trend["Month"].iloc[::tick_step],
    rotation=45, ha="right"
)
plt.tight_layout()
plt.savefig("Q17_Monthly_Sales_Trend.png")
plt.close()
print("✔  Q17 chart saved → Q17_Monthly_Sales_Trend.png")


# =============================================================
# Q18 – Horizontal Bar Chart: Top 10 Products by Sales
# =============================================================
fig, ax = plt.subplots(figsize=(10, 7))
colors = sns.color_palette("rocket_r", len(top10_products))
ax.barh(top10_products["ProductName"][::-1],
        top10_products["Total Sales"][::-1],
        color=colors[::-1])
ax.set_title("Q18 – Top 10 Products by Sales", fontweight="bold")
ax.set_xlabel("Total Sales (₹)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(
    lambda x, _: f"₹{x/1e3:.0f}K"))
for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
plt.tight_layout()
plt.savefig("Q18_Top10_Products.png")
plt.close()
print("✔  Q18 chart saved → Q18_Top10_Products.png")


print("\n" + "=" * 60)
print("✅  Analysis Complete – All questions answered & charts saved.")
print("=" * 60)
