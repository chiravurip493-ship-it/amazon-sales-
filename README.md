# Amazon India — Sales Data Analysis (Mini Project)

This repository contains Python-based data analysis and visualizations completed as part of the Excel to Python Bootcamp mini-project. 

The analysis processes a dataset of 100,000 orders to extract performance metrics, customer behavior insights, and monthly trends.

## 📂 Project Structure

- **[Amazon.csv](file:///Users/pranav/Desktop/files/Amazon.csv)**: Raw sales transactions dataset (100,000 rows).
- **[Amazon_Sales_Analysis.py](file:///Users/pranav/Desktop/files/Amazon_Sales_Analysis.py)**: Main Python execution script.
- **[Amazon_Sales_Analysis_Report.html](file:///Users/pranav/Desktop/files/Amazon_Sales_Analysis_Report.html)**: Interactive, beautifully designed HTML report showcasing the results.
- **Charts**:
  - `Q15_Sales_by_State.png`: Bar chart displaying total sales across states.
  - `Q16_Category_Sales_Pie.png`: Pie chart representing category-wise sales share.
  - `Q17_Monthly_Sales_Trend.png`: Line chart depicting monthly sales trends over time.
  - `Q18_Top10_Products.png`: Horizontal bar chart listing the top 10 products by sales value.

---

## ⚡ Execution

To run the Python script locally:

```bash
# Install required libraries
pip3 install pandas matplotlib seaborn

# Run the python script
python3 Amazon_Sales_Analysis.py
```

---

## 📈 Analysis Results Summary

### Core Key Performance Indicators (KPIs)
* **Total Sales Volume**: ₹91,825,647.92
* **Total Net Profit**: ₹12,935,688.54
* **Average Ticket Size (AOV)**: ₹918.26
* **Total Transactions**: 100,000 orders

### Strategic Takeaways
1. **Top State**: Texas (TX) generated ₹22.86M in sales, followed by California (CA) with ₹18.23M. Arizona (AZ) was the lowest at ₹4.50M.
2. **Top Category**: Electronics contributed ₹15.58M, closely followed by Sports & Outdoors at ₹15.35M.
3. **Preferred Payments**: Credit Card is the most popular transaction mode (35,038 orders), while Cash on Delivery is the lowest (4,928 orders).
4. **Key Recommendations**:
   - Focus on improving profit margins in lower-margin segments like Home & Kitchen (13.97%).
   - Promote digital payments (UPI / Amazon Pay) to reduce high operational handling fees.
   - Design target campaigns for underperforming states like Arizona (AZ).
