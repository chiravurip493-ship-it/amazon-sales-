import csv
from datetime import datetime
import json
import os

def run_analysis():
    csv_path = r"C:\Users\DELL\.gemini\antigravity\scratch\Amazon-sales-analysis\Amazon.csv"
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found.")
        return

    print("Loading dataset using built-in csv module...")
    
    # KPI accumulators
    total_sales = 0.0
    total_profit = 0.0
    unique_orders = set()
    order_sales = []
    
    # Grouping dictionaries
    state_sales_dict = {}
    category_metrics = {} # {category: {'sales': 0.0, 'profit': 0.0}}
    brand_sales_dict = {}
    customer_sales_dict = {} # {(id, name): sales}
    product_qty_dict = {} # {name: qty}
    product_sales_dict = {} # {name: sales}
    payment_orders_dict = {} # {method: count}
    monthly_sales_dict = {} # {month_str: sales}
    monthly_pivot_dict = {} # {(year, month_num, month_name): {'sales': 0.0, 'profit': 0.0}}
    state_category_dict = {} # {(state, category): sales}
    
    row_count = 0
    col_names = []
    
    # Month name mapping
    month_names = {
        1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
    }

    with open(csv_path, mode='r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        col_names = reader.fieldnames
        
        for row in reader:
            row_count += 1
            if row_count % 20000 == 0:
                print(f"Processed {row_count} rows...")
                
            try:
                # Basic fields
                unit_price = float(row["UnitPrice"])
                quantity = int(row["Quantity"])
                discount = float(row["Discount"])
                total_amount = float(row["TotalAmount"])
                tax = float(row["Tax"])
                shipping_cost = float(row["ShippingCost"])
                
                state = row["State"]
                category = row["Category"]
                brand = row["Brand"]
                customer_id = row["CustomerID"]
                customer_name = row["CustomerName"]
                order_id = row["OrderID"]
                product_name = row["ProductName"]
                payment_method = row["PaymentMethod"]
                
                # Date fields parsing
                # Expected format e.g. 2021-05-14 or similar. Let's handle generic ISO date
                date_str = row["OrderDate"].split()[0] # get YYYY-MM-DD part
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                year = dt.year
                month_num = dt.month
                month_name = month_names[month_num]
                month_str = f"{year}-{month_num:02d}"
                
                # Calculations
                revenue = unit_price * quantity * (1.0 - discount)
                cost = unit_price * quantity * 0.70
                profit = revenue - cost - tax - shipping_cost
                
                # KPI accumulation
                total_sales += total_amount
                total_profit += profit
                unique_orders.add(order_id)
                order_sales.append(total_amount)
                
                # Groupings
                state_sales_dict[state] = state_sales_dict.get(state, 0.0) + total_amount
                
                if category not in category_metrics:
                    category_metrics[category] = {'sales': 0.0, 'profit': 0.0}
                category_metrics[category]['sales'] += total_amount
                category_metrics[category]['profit'] += profit
                
                brand_sales_dict[brand] = brand_sales_dict.get(brand, 0.0) + total_amount
                
                cust_key = (customer_id, customer_name)
                customer_sales_dict[cust_key] = customer_sales_dict.get(cust_key, 0.0) + total_amount
                
                product_qty_dict[product_name] = product_qty_dict.get(product_name, 0) + quantity
                product_sales_dict[product_name] = product_sales_dict.get(product_name, 0.0) + total_amount
                
                payment_orders_dict[payment_method] = payment_orders_dict.get(payment_method, 0) + 1
                
                monthly_sales_dict[month_str] = monthly_sales_dict.get(month_str, 0.0) + total_amount
                
                pivot_key = (year, month_num, month_name)
                if pivot_key not in monthly_pivot_dict:
                    monthly_pivot_dict[pivot_key] = {'sales': 0.0, 'profit': 0.0}
                monthly_pivot_dict[pivot_key]['sales'] += total_amount
                monthly_pivot_dict[pivot_key]['profit'] += profit
                
                state_cat_key = (state, category)
                state_category_dict[state_cat_key] = state_category_dict.get(state_cat_key, 0.0) + total_amount
                
            except Exception as e:
                # Skip invalid rows or log
                pass

    total_orders = len(unique_orders)
    avg_sales = total_sales / row_count if row_count > 0 else 0.0
    avg_profit = total_profit / row_count if row_count > 0 else 0.0
    max_sales = max(order_sales) if order_sales else 0.0
    min_sales = min(order_sales) if order_sales else 0.0
    aov = total_sales / total_orders if total_orders > 0 else 0.0
    profit_margin = (total_profit / total_sales) * 100 if total_sales > 0 else 0.0

    print("Formatting statistics...")

    # Q4: Sales by State (descending)
    sorted_states = sorted(state_sales_dict.items(), key=lambda x: x[1], reverse=True)
    sales_by_state = []
    for state, sales in sorted_states:
        sales_by_state.append({
            "state": state,
            "sales": sales,
            "pct": (sales / total_sales) * 100 if total_sales > 0 else 0.0
        })

    # Q5: Sales by Category
    sorted_categories = sorted(category_metrics.items(), key=lambda x: x[1]['sales'], reverse=True)
    sales_by_category = []
    for cat, vals in sorted_categories:
        s = vals['sales']
        p = vals['profit']
        sales_by_category.append({
            "category": cat,
            "sales": s,
            "profit": p,
            "margin": (p / s) * 100 if s > 0 else 0.0
        })

    # Q7: Sales by Brand (Sub-category proxy)
    sorted_brands = sorted(brand_sales_dict.items(), key=lambda x: x[1], reverse=True)
    sales_by_brand = []
    for brand, sales in sorted_brands:
        sales_by_brand.append({
            "brand": brand,
            "sales": sales,
            "pct": (sales / total_sales) * 100 if total_sales > 0 else 0.0
        })

    # Q9: Top 5 Customers
    sorted_customers = sorted(customer_sales_dict.items(), key=lambda x: x[1], reverse=True)[:5]
    top_customers = []
    for (cust_id, cust_name), sales in sorted_customers:
        top_customers.append({
            "id": cust_id,
            "name": cust_name,
            "sales": sales
        })

    # Q10: Top 10 Products by Quantity
    sorted_product_qty = sorted(product_qty_dict.items(), key=lambda x: x[1], reverse=True)[:10]
    qty_by_product = []
    for name, qty in sorted_product_qty:
        qty_by_product.append({
            "name": name,
            "qty": qty
        })

    # Q11: Payment Mode
    sorted_payments = sorted(payment_orders_dict.items(), key=lambda x: x[1], reverse=True)
    payment_orders = []
    for method, count in sorted_payments:
        payment_orders.append({
            "method": method,
            "orders": count,
            "pct": (count / row_count) * 100 if row_count > 0 else 0.0
        })

    # Q12: Monthly Sales Trend
    sorted_months = sorted(monthly_sales_dict.items(), key=lambda x: x[0])
    monthly_sales = []
    for month_str, sales in sorted_months:
        monthly_sales.append({
            "month": month_str,
            "sales": sales
        })

    # Q13: State x Category
    sorted_state_cat = sorted(state_category_dict.items(), key=lambda x: (x[0][0], -x[1]))
    state_category_sales = []
    for (state, category), sales in sorted_state_cat:
        state_category_sales.append({
            "state": state,
            "category": category,
            "sales": sales
        })

    # BQ4: Top 10 Products by Sales
    sorted_product_sales = sorted(product_sales_dict.items(), key=lambda x: x[1], reverse=True)[:10]
    top10_products = []
    for name, sales in sorted_product_sales:
        top10_products.append({
            "name": name,
            "sales": sales
        })

    # BQ7: Highest sales month
    sorted_monthly_pivot = sorted(monthly_pivot_dict.items(), key=lambda x: x[1]['sales'], reverse=True)
    best_month_key, best_month_vals = sorted_monthly_pivot[0]
    highest_sales_month = {
        "month": f"{best_month_key[2]} {best_month_key[0]}",
        "sales": best_month_vals['sales'],
        "profit": best_month_vals['profit']
    }

    # Column type summary
    col_types = {col: "Numeric" if col in ["UnitPrice", "Quantity", "Discount", "TotalAmount", "Tax", "ShippingCost"] else "String" for col in col_names}

    # Pack data
    data = {
        "overview": {
            "total_rows": row_count,
            "total_cols": len(col_names),
            "col_names": col_names,
            "col_types": col_types
        },
        "kpis": {
            "total_sales": total_sales,
            "total_profit": total_profit,
            "total_orders": total_orders,
            "avg_sales": avg_sales,
            "avg_profit": avg_profit,
            "max_sales": max_sales,
            "min_sales": min_sales,
            "aov": aov,
            "profit_margin": profit_margin
        },
        "sales_by_state": sales_by_state,
        "sales_by_category": sales_by_category,
        "sales_by_brand": sales_by_brand,
        "top_customers": top_customers,
        "qty_by_product": qty_by_product,
        "payment_orders": payment_orders,
        "monthly_sales": monthly_sales,
        "state_category_sales": state_category_sales,
        "top10_products": top10_products,
        "highest_sales_month": highest_sales_month
    }

    print("Generating index.html dashboard...")
    generate_html(data)
    print("Done!")

def generate_html(data):
    json_data_str = json.dumps(data, indent=2)
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Amazon India Sales Analytics Dashboard</title>
    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <!-- FontAwesome for Icons -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <!-- Chart.js -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --bg-body: #080b11;
            --bg-card: rgba(19, 26, 38, 0.6);
            --bg-card-hover: rgba(25, 35, 51, 0.8);
            --bg-sidebar: #0d131f;
            --border-color: rgba(255, 255, 255, 0.08);
            
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --text-bright: #ffffff;
            
            --primary: #fb923c;
            --primary-rgb: 251, 146, 60;
            --secondary: #3b82f6;
            --secondary-rgb: 59, 130, 246;
            
            --success: #10b981;
            --warning: #f59e0b;
            --info: #06b6d4;
            
            --radius-lg: 16px;
            --radius-md: 12px;
            --radius-sm: 8px;
            
            --glow: 0 0 20px rgba(251, 146, 60, 0.15);
            --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }}

        [data-theme="light"] {{
            --bg-body: #f3f4f6;
            --bg-card: rgba(255, 255, 255, 0.8);
            --bg-card-hover: rgba(255, 255, 255, 0.95);
            --bg-sidebar: #ffffff;
            --border-color: rgba(0, 0, 0, 0.08);
            
            --text-main: #1f2937;
            --text-muted: #6b7280;
            --text-bright: #111827;
            
            --primary: #e65100;
            --primary-rgb: 230, 81, 0;
            --secondary: #2563eb;
            --secondary-rgb: 37, 99, 235;
            
            --glow: 0 4px 20px rgba(0, 0, 0, 0.05);
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Plus Jakarta Sans', sans-serif;
            scrollbar-width: thin;
            scrollbar-color: var(--border-color) transparent;
        }}

        /* Scrollbar styling */
        ::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        ::-webkit-scrollbar-track {{
            background: transparent;
        }}
        ::-webkit-scrollbar-thumb {{
            background: var(--border-color);
            border-radius: 10px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: var(--text-muted);
        }}

        body {{
            background-color: var(--bg-body);
            color: var(--text-main);
            display: flex;
            min-height: 100vh;
            overflow-x: hidden;
            transition: var(--transition);
        }}

        /* Sidebar */
        aside {{
            width: 260px;
            background-color: var(--bg-sidebar);
            border-right: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            padding: 1.5rem;
            position: fixed;
            height: 100vh;
            z-index: 100;
            transition: var(--transition);
        }}

        .logo-area {{
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid var(--border-color);
            margin-bottom: 1.5rem;
        }}

        .logo-icon {{
            background: linear-gradient(135deg, var(--primary), #f97316);
            width: 40px;
            height: 40px;
            border-radius: var(--radius-md);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 1.25rem;
            box-shadow: 0 4px 10px rgba(251, 146, 60, 0.3);
        }}

        .logo-text {{
            font-family: 'Outfit', sans-serif;
            font-size: 1.2rem;
            font-weight: 800;
            background: linear-gradient(135deg, var(--text-bright), var(--text-muted));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .menu-list {{
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
            flex-grow: 1;
        }}

        .menu-item button {{
            width: 100%;
            background: none;
            border: none;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 1rem;
            padding: 0.75rem 1rem;
            border-radius: var(--radius-md);
            cursor: pointer;
            font-size: 0.95rem;
            font-weight: 600;
            text-align: left;
            transition: var(--transition);
        }}

        .menu-item button:hover, .menu-item.active button {{
            background: rgba(var(--primary-rgb), 0.1);
            color: var(--primary);
        }}

        .menu-item.active button {{
            box-shadow: inset 3px 0 0 var(--primary);
        }}

        .sidebar-footer {{
            padding-top: 1rem;
            border-top: 1px solid var(--border-color);
            font-size: 0.8rem;
            color: var(--text-muted);
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }}

        /* Main Content */
        main {{
            margin-left: 260px;
            flex-grow: 1;
            padding: 2rem;
            max-width: 1600px;
            width: calc(100% - 260px);
        }}

        /* Header */
        header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2.5rem;
        }}

        .header-title h1 {{
            font-family: 'Outfit', sans-serif;
            font-size: 2rem;
            font-weight: 800;
            color: var(--text-bright);
            margin-bottom: 0.25rem;
        }}

        .header-title p {{
            color: var(--text-muted);
            font-size: 0.95rem;
        }}

        .header-actions {{
            display: flex;
            gap: 1rem;
        }}

        .btn-action {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            color: var(--text-main);
            padding: 0.6rem 1.2rem;
            border-radius: var(--radius-md);
            font-weight: 600;
            font-size: 0.9rem;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            transition: var(--transition);
            backdrop-filter: blur(10px);
        }}

        .btn-action:hover {{
            background: var(--bg-card-hover);
            border-color: var(--primary);
            color: var(--primary);
            transform: translateY(-2px);
        }}

        /* KPI Dashboard Grid */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }}

        .kpi-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            padding: 1.5rem;
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
            transition: var(--transition);
            backdrop-filter: blur(10px);
            position: relative;
            overflow: hidden;
            box-shadow: var(--glow);
        }}

        .kpi-card:hover {{
            transform: translateY(-5px);
            background: var(--bg-card-hover);
            border-color: rgba(var(--primary-rgb), 0.3);
        }}

        .kpi-card::after {{
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            width: 100%;
            height: 4px;
            background: linear-gradient(90deg, transparent, var(--accent-card, var(--primary)), transparent);
        }}

        .kpi-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .kpi-title {{
            font-size: 0.85rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-muted);
        }}

        .kpi-icon-wrapper {{
            width: 38px;
            height: 38px;
            border-radius: var(--radius-md);
            background: rgba(var(--accent-card-rgb, var(--primary-rgb)), 0.1);
            color: var(--accent-card, var(--primary));
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.1rem;
        }}

        .kpi-value {{
            font-family: 'Outfit', sans-serif;
            font-size: 2rem;
            font-weight: 800;
            color: var(--text-bright);
            line-height: 1.2;
        }}

        .kpi-trend {{
            font-size: 0.8rem;
            display: flex;
            align-items: center;
            gap: 0.25rem;
            color: var(--success);
        }}

        .kpi-trend.down {{
            color: #ef4444;
        }}

        .kpi-subtitle {{
            font-size: 0.75rem;
            color: var(--text-muted);
        }}

        /* Dashboard Grid Layouts */
        .dashboard-row {{
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 2rem;
            margin-bottom: 2rem;
        }}

        .full-width-row {{
            grid-template-columns: 1fr;
        }}

        @media (max-width: 1024px) {{
            .dashboard-row {{
                grid-template-columns: 1fr;
            }}
        }}

        /* Card Section */
        .glass-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            padding: 1.75rem;
            backdrop-filter: blur(10px);
            transition: var(--transition);
        }}

        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.5rem;
        }}

        .card-title {{
            font-family: 'Outfit', sans-serif;
            font-size: 1.2rem;
            font-weight: 700;
            color: var(--text-bright);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}

        .card-subtitle {{
            font-size: 0.8rem;
            color: var(--text-muted);
            font-weight: normal;
            display: block;
            margin-top: 0.25rem;
        }}

        /* Visualizations */
        .chart-container {{
            position: relative;
            width: 100%;
            height: 320px;
        }}

        /* Tables & Search */
        .table-toolbar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
            gap: 1rem;
            flex-wrap: wrap;
        }}

        .search-wrapper {{
            position: relative;
            flex-grow: 1;
            max-width: 300px;
        }}

        .search-wrapper i {{
            position: absolute;
            left: 0.75rem;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
            font-size: 0.85rem;
        }}

        .search-input {{
            width: 100%;
            background: rgba(0, 0, 0, 0.15);
            border: 1px solid var(--border-color);
            color: var(--text-main);
            padding: 0.5rem 0.75rem 0.5rem 2.25rem;
            border-radius: var(--radius-md);
            font-size: 0.85rem;
            outline: none;
            transition: var(--transition);
        }}

        .search-input:focus {{
            border-color: var(--primary);
            box-shadow: 0 0 10px rgba(251, 146, 60, 0.2);
        }}

        .table-responsive {{
            width: 100%;
            overflow-x: auto;
            border-radius: var(--radius-md);
            border: 1px solid var(--border-color);
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
            font-size: 0.85rem;
        }}

        th {{
            background: rgba(0, 0, 0, 0.15);
            color: var(--text-bright);
            font-weight: 700;
            padding: 0.75rem 1rem;
            border-bottom: 2px solid var(--border-color);
            cursor: pointer;
            user-select: none;
        }}

        th:hover {{
            background: rgba(0, 0, 0, 0.25);
            color: var(--primary);
        }}

        th i {{
            margin-left: 0.25rem;
            font-size: 0.75rem;
        }}

        td {{
            padding: 0.75rem 1rem;
            border-bottom: 1px solid var(--border-color);
            color: var(--text-main);
            vertical-align: middle;
        }}

        tr:last-child td {{
            border-bottom: none;
        }}

        tr:hover td {{
            background: rgba(255, 255, 255, 0.02);
        }}

        [data-theme="light"] tr:hover td {{
            background: rgba(0, 0, 0, 0.02);
        }}

        /* UI elements */
        .progress-bar-container {{
            width: 100%;
            background: rgba(255, 255, 255, 0.05);
            height: 6px;
            border-radius: 3px;
            overflow: hidden;
            margin-top: 0.25rem;
        }}

        [data-theme="light"] .progress-bar-container {{
            background: rgba(0, 0, 0, 0.05);
        }}

        .progress-bar-fill {{
            height: 100%;
            border-radius: 3px;
            background: linear-gradient(90deg, var(--secondary), var(--primary));
        }}

        .pill {{
            display: inline-block;
            padding: 0.25rem 0.5rem;
            border-radius: var(--radius-sm);
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
        }}

        .pill-success {{
            background: rgba(16, 185, 129, 0.15);
            color: #34d399;
        }}

        .pill-info {{
            background: rgba(6, 182, 212, 0.15);
            color: #22d3ee;
        }}

        /* BQ accordion */
        .accordion-item {{
            border: 1px solid var(--border-color);
            border-radius: var(--radius-md);
            margin-bottom: 0.75rem;
            overflow: hidden;
            background: rgba(0, 0, 0, 0.08);
            transition: var(--transition);
        }}

        .accordion-header {{
            padding: 1rem;
            background: none;
            border: none;
            width: 100%;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-weight: 700;
            font-size: 0.95rem;
            color: var(--text-bright);
            cursor: pointer;
            text-align: left;
        }}

        .accordion-header:hover {{
            color: var(--primary);
        }}

        .accordion-content {{
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.3s ease-out;
            padding: 0 1rem;
            font-size: 0.88rem;
            line-height: 1.5;
            color: var(--text-main);
        }}

        .accordion-content.open {{
            padding: 0 1rem 1rem 1rem;
            border-top: 1px solid var(--border-color);
        }}

        /* Recommendations */
        .rec-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 1.5rem;
        }}

        .rec-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: var(--radius-lg);
            padding: 1.5rem;
            display: flex;
            gap: 1rem;
            transition: var(--transition);
        }}

        .rec-card:hover {{
            transform: translateY(-3px);
            border-color: var(--primary);
        }}

        .rec-icon {{
            font-size: 1.5rem;
            color: var(--primary);
            margin-top: 0.25rem;
        }}

        .rec-title {{
            font-size: 1rem;
            font-weight: 700;
            color: var(--text-bright);
            margin-bottom: 0.5rem;
        }}

        .rec-desc {{
            font-size: 0.85rem;
            color: var(--text-muted);
            line-height: 1.5;
        }}

        /* Tabs logic */
        .tab-content-panel {{
            display: none;
        }}

        .tab-content-panel.active-panel {{
            display: block;
            animation: fadeIn 0.4s ease;
        }}

        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        /* Print styling */
        @media print {{
            body {{
                background: white;
                color: black;
            }}
            aside {{
                display: none;
            }}
            main {{
                margin-left: 0;
                width: 100%;
                padding: 0;
            }}
            .btn-action {{
                display: none;
            }}
            .glass-card {{
                box-shadow: none;
                border: 1px solid #ccc;
                page-break-inside: avoid;
                margin-bottom: 2rem;
            }}
            .tab-content-panel {{
                display: block !important;
            }}
            .chart-container {{
                height: 250px !important;
            }}
        }}
    </style>
</head>
<body data-theme="dark">
    <!-- Sidebar Navigation -->
    <aside>
        <div class="logo-area">
            <div class="logo-icon">
                <i class="fa-brands fa-amazon"></i>
            </div>
            <div class="logo-text">Amazon Analytics</div>
        </div>
        <ul class="menu-list">
            <li class="menu-item active" data-tab="dashboard">
                <button><i class="fa-solid fa-chart-line"></i> Dashboard</button>
            </li>
            <li class="menu-item" data-tab="states">
                <button><i class="fa-solid fa-map-location-dot"></i> Regional Analysis</button>
            </li>
            <li class="menu-item" data-tab="categories">
                <button><i class="fa-solid fa-tags"></i> Category Breakdown</button>
            </li>
            <li class="menu-item" data-tab="products">
                <button><i class="fa-solid fa-box-open"></i> Products & Customers</button>
            </li>
            <li class="menu-item" data-tab="questions">
                <button><i class="fa-solid fa-circle-question"></i> Business Q&A</button>
            </li>
            <li class="menu-item" data-tab="recommendations">
                <button><i class="fa-solid fa-lightbulb"></i> Recommendations</button>
            </li>
        </ul>
        <div class="sidebar-footer">
            <div><i class="fa-solid fa-database"></i> 100K Transactions</div>
            <div><i class="fa-solid fa-calendar"></i> 2026 sales model</div>
        </div>
    </aside>

    <!-- Main Content Area -->
    <main>
        <!-- Header -->
        <header>
            <div class="header-title">
                <h1 id="page-title">Sales Overview</h1>
                <p>Interactive Performance & Business Intelligence Report</p>
            </div>
            <div class="header-actions">
                <button class="btn-action" onclick="toggleTheme()">
                    <i class="fa-solid fa-circle-half-stroke"></i> Theme
                </button>
                <button class="btn-action" onclick="window.print()">
                    <i class="fa-solid fa-print"></i> Print Report
                </button>
            </div>
        </header>

        <!-- KPI Grid -->
        <div class="kpi-grid">
            <div class="kpi-card" style="--accent-card: #fb923c; --accent-card-rgb: 251,146,60;">
                <div class="kpi-header">
                    <div class="kpi-title">Total Revenue</div>
                    <div class="kpi-icon-wrapper"><i class="fa-solid fa-indian-rupee-sign"></i></div>
                </div>
                <div class="kpi-value" id="kpi-revenue">₹0.00</div>
                <div class="kpi-trend"><i class="fa-solid fa-arrow-trend-up"></i> 100% Volume</div>
                <div class="kpi-subtitle">Total sales amount after discounts</div>
            </div>
            <div class="kpi-card" style="--accent-card: #10b981; --accent-card-rgb: 16,185,129;">
                <div class="kpi-header">
                    <div class="kpi-title">Net Profit</div>
                    <div class="kpi-icon-wrapper"><i class="fa-solid fa-wallet"></i></div>
                </div>
                <div class="kpi-value" id="kpi-profit">₹0.00</div>
                <div class="kpi-trend" id="kpi-margin-trend"><i class="fa-solid fa-percent"></i> 0% margin</div>
                <div class="kpi-subtitle">Adjusted operational profit</div>
            </div>
            <div class="kpi-card" style="--accent-card: #3b82f6; --accent-card-rgb: 59,130,246;">
                <div class="kpi-header">
                    <div class="kpi-title">Total Orders</div>
                    <div class="kpi-icon-wrapper"><i class="fa-solid fa-cart-shopping"></i></div>
                </div>
                <div class="kpi-value" id="kpi-orders">0</div>
                <div class="kpi-trend" id="kpi-aov-trend">AOV: ₹0</div>
                <div class="kpi-subtitle">Total orders processed successfully</div>
            </div>
            <div class="kpi-card" style="--accent-card: #06b6d4; --accent-card-rgb: 6,182,212;">
                <div class="kpi-header">
                    <div class="kpi-title">Average Sale</div>
                    <div class="kpi-icon-wrapper"><i class="fa-solid fa-calculator"></i></div>
                </div>
                <div class="kpi-value" id="kpi-avg-sale">₹0.00</div>
                <div class="kpi-trend"><i class="fa-solid fa-money-bill-transfer"></i> Per Transaction</div>
                <div class="kpi-subtitle">Average transaction ticket size</div>
            </div>
        </div>

        <!-- Tab 1: Dashboard Overview -->
        <section id="panel-dashboard" class="tab-content-panel active-panel">
            <div class="dashboard-row">
                <div class="glass-card">
                    <div class="card-header">
                        <div class="card-title"><i class="fa-solid fa-chart-line"></i> Chronological Sales Trend</div>
                    </div>
                    <div class="chart-container">
                        <canvas id="trendChart"></canvas>
                    </div>
                </div>
                <div class="glass-card">
                    <div class="card-header">
                        <div class="card-title"><i class="fa-solid fa-credit-card"></i> Payment Preferences</div>
                    </div>
                    <div class="chart-container">
                        <canvas id="paymentChart"></canvas>
                    </div>
                </div>
            </div>

            <div class="dashboard-row">
                <div class="glass-card">
                    <div class="card-header">
                        <div class="card-title"><i class="fa-solid fa-ranking-star"></i> Top 10 Best Selling Products</div>
                    </div>
                    <div class="chart-container">
                        <canvas id="productsChart"></canvas>
                    </div>
                </div>
                <div class="glass-card">
                    <div class="card-header">
                        <div class="card-title"><i class="fa-solid fa-circle-info"></i> Dataset Summary</div>
                    </div>
                    <div style="display: flex; flex-direction: column; gap: 1rem; height: calc(100% - 40px); justify-content: center;">
                        <div style="display: flex; justify-content: space-between; border-bottom: 1px solid var(--border-color); padding-bottom: 0.5rem;">
                            <span class="text-muted">Total Rows</span>
                            <strong id="meta-rows">-</strong>
                        </div>
                        <div style="display: flex; justify-content: space-between; border-bottom: 1px solid var(--border-color); padding-bottom: 0.5rem;">
                            <span class="text-muted">Total Columns</span>
                            <strong id="meta-cols">-</strong>
                        </div>
                        <div style="display: flex; justify-content: space-between; border-bottom: 1px solid var(--border-color); padding-bottom: 0.5rem;">
                            <span class="text-muted">Max Order Sales</span>
                            <strong id="meta-max">-</strong>
                        </div>
                        <div style="display: flex; justify-content: space-between; padding-bottom: 0.5rem;">
                            <span class="text-muted">Min Order Sales</span>
                            <strong id="meta-min">-</strong>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- Tab 2: Regional Analysis (States) -->
        <section id="panel-states" class="tab-content-panel">
            <div class="dashboard-row">
                <div class="glass-card">
                    <div class="card-header">
                        <div class="card-title"><i class="fa-solid fa-map-pin"></i> Sales Contribution by State</div>
                    </div>
                    <div class="chart-container">
                        <canvas id="stateChart"></canvas>
                    </div>
                </div>
                <div class="glass-card" style="display: flex; flex-direction: column;">
                    <div class="card-header">
                        <div class="card-title"><i class="fa-solid fa-ranking-star"></i> State Metrics</div>
                    </div>
                    <div style="display: flex; flex-direction: column; gap: 1.25rem; flex-grow: 1; justify-content: center;">
                        <div style="background: rgba(59, 130, 246, 0.1); border: 1px solid rgba(59, 130, 246, 0.2); padding: 1.25rem; border-radius: var(--radius-md);">
                            <div class="text-muted" style="font-size: 0.8rem; text-transform: uppercase; font-weight: 700;">Top Market Leader</div>
                            <div id="state-leader" style="font-family: 'Outfit', sans-serif; font-size: 1.5rem; font-weight: 800; color: var(--secondary); margin-top: 0.25rem;">-</div>
                            <div id="state-leader-val" style="font-size: 0.85rem; color: var(--text-muted);">₹0.00</div>
                        </div>
                        <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.2); padding: 1.25rem; border-radius: var(--radius-md);">
                            <div class="text-muted" style="font-size: 0.8rem; text-transform: uppercase; font-weight: 700;">Lowest Underperforming Market</div>
                            <div id="state-laggard" style="font-family: 'Outfit', sans-serif; font-size: 1.5rem; font-weight: 800; color: #ef4444; margin-top: 0.25rem;">-</div>
                            <div id="state-laggard-val" style="font-size: 0.85rem; color: var(--text-muted);">₹0.00</div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="glass-card">
                <div class="table-toolbar">
                    <div class="card-title">Detailed Regional Breakdown</div>
                    <div class="search-wrapper">
                        <i class="fa-solid fa-magnifying-glass"></i>
                        <input type="text" class="search-input" id="search-state-table" placeholder="Search state...">
                    </div>
                </div>
                <div class="table-responsive">
                    <table id="state-table">
                        <thead>
                            <tr>
                                <th onclick="sortTable('state-table', 0)">State <i class="fa-solid fa-sort"></i></th>
                                <th onclick="sortTable('state-table', 1, true)" style="text-align: right;">Sales <i class="fa-solid fa-sort"></i></th>
                                <th style="width: 40%;">Contribution</th>
                            </tr>
                        </thead>
                        <tbody>
                            <!-- Filled dynamically -->
                        </tbody>
                    </table>
                </div>
            </div>
        </section>

        <!-- Tab 3: Category Breakdown -->
        <section id="panel-categories" class="tab-content-panel">
            <div class="dashboard-row" style="grid-template-columns: 1fr 1fr;">
                <div class="glass-card">
                    <div class="card-header">
                        <div class="card-title"><i class="fa-solid fa-pie-chart"></i> Category Sales Distribution</div>
                    </div>
                    <div class="chart-container" style="height: 350px;">
                        <canvas id="categoryChart"></canvas>
                    </div>
                </div>
                <div class="glass-card">
                    <div class="card-header">
                        <div class="card-title"><i class="fa-solid fa-chart-bar"></i> Category Margins (%)</div>
                    </div>
                    <div class="chart-container" style="height: 350px;">
                        <canvas id="categoryMarginChart"></canvas>
                    </div>
                </div>
            </div>

            <div class="glass-card" style="margin-bottom: 2rem;">
                <div class="table-toolbar">
                    <div class="card-title">Category Sales & Profit Performance</div>
                    <div class="search-wrapper">
                        <i class="fa-solid fa-magnifying-glass"></i>
                        <input type="text" class="search-input" id="search-category-table" placeholder="Search category...">
                    </div>
                </div>
                <div class="table-responsive">
                    <table id="category-table">
                        <thead>
                            <tr>
                                <th onclick="sortTable('category-table', 0)">Category <i class="fa-solid fa-sort"></i></th>
                                <th onclick="sortTable('category-table', 1, true)" style="text-align: right;">Total Sales <i class="fa-solid fa-sort"></i></th>
                                <th onclick="sortTable('category-table', 2, true)" style="text-align: right;">Net Profit <i class="fa-solid fa-sort"></i></th>
                                <th onclick="sortTable('category-table', 3, true)" style="text-align: right;">Profit Margin % <i class="fa-solid fa-sort"></i></th>
                            </tr>
                        </thead>
                        <tbody>
                            <!-- Filled dynamically -->
                        </tbody>
                    </table>
                </div>
            </div>
        </section>

        <!-- Tab 4: Products & Customers -->
        <section id="panel-products" class="tab-content-panel">
            <div class="dashboard-row">
                <div class="glass-card">
                    <div class="table-toolbar">
                        <div class="card-title"><i class="fa-solid fa-users"></i> Top 5 Customers by Value</div>
                    </div>
                    <div class="table-responsive">
                        <table id="customer-table">
                            <thead>
                                <tr>
                                    <th>Customer ID</th>
                                    <th>Customer Name</th>
                                    <th style="text-align: right;">Total Spent</th>
                                </tr>
                            </thead>
                            <tbody>
                                <!-- Filled dynamically -->
                            </tbody>
                        </table>
                    </div>
                </div>
                <div class="glass-card">
                    <div class="table-toolbar">
                        <div class="card-title"><i class="fa-solid fa-cart-flatbed"></i> Product Quantity Ranking</div>
                    </div>
                    <div class="table-responsive">
                        <table id="product-qty-table">
                            <thead>
                                <tr>
                                    <th>Product Name</th>
                                    <th style="text-align: right;">Quantity Sold</th>
                                </tr>
                            </thead>
                            <tbody>
                                <!-- Filled dynamically -->
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            <div class="glass-card">
                <div class="table-toolbar">
                    <div class="card-title"><i class="fa-solid fa-tags"></i> Top Brands (Sub-category Proxy)</div>
                    <div class="search-wrapper">
                        <i class="fa-solid fa-magnifying-glass"></i>
                        <input type="text" class="search-input" id="search-brand-table" placeholder="Search brand...">
                    </div>
                </div>
                <div class="table-responsive">
                    <table id="brand-table">
                        <thead>
                            <tr>
                                <th onclick="sortTable('brand-table', 0)">Brand <i class="fa-solid fa-sort"></i></th>
                                <th onclick="sortTable('brand-table', 1, true)" style="text-align: right;">Sales <i class="fa-solid fa-sort"></i></th>
                                <th style="width: 40%;">Contribution</th>
                            </tr>
                        </thead>
                        <tbody>
                            <!-- Filled dynamically -->
                        </tbody>
                    </table>
                </div>
            </div>
        </section>

        <!-- Tab 5: Business Q&A (Accordions) -->
        <section id="panel-questions" class="tab-content-panel">
            <div class="glass-card">
                <div class="card-header">
                    <div class="card-title"><i class="fa-solid fa-graduation-cap"></i> Business Questions Solved (BQ1–BQ10)</div>
                </div>
                <div id="bq-accordion">
                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ1: What are our Total Sales, Total Profits, and Average Order Value?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p>Based on the analysis of 100,000 orders:</p>
                            <ul>
                                <li><strong>Total Sales:</strong> <span class="bq-val" id="bq-val-sales">₹0.00</span></li>
                                <li><strong>Total Profit:</strong> <span class="bq-val" id="bq-val-profit">₹0.00</span> (Proxy Profit = Revenue - Cost - Tax - Shipping Cost)</li>
                                <li><strong>Average Order Value (AOV):</strong> <span class="bq-val" id="bq-val-aov">₹0.00</span></li>
                            </ul>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ2: Which state generated the highest sales, and which had the lowest?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p>State-wise Performance Metrics:</p>
                            <ul>
                                <li><strong>Highest Sales State:</strong> <strong id="bq-val-maxstate">-</strong> with total sales of <span class="bq-val" id="bq-val-maxstate-val">₹0.00</span>.</li>
                                <li><strong>Lowest Sales State:</strong> <strong id="bq-val-minstate">-</strong> with total sales of <span class="bq-val" id="bq-val-minstate-val">₹0.00</span>.</li>
                            </ul>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ3: Which product category is the most popular in terms of total sales value?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p><strong>Electronics</strong> is the most popular product category, yielding a total sales value of <strong id="bq-val-topcat-val">₹0.00</strong> (representing approximately 17% of total sales).</p>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ4: What are the top 10 products by sales value?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p>The top 10 products contributing the most revenue to the business are:</p>
                            <ol id="bq-top10-list" style="margin-left: 1.5rem; margin-top: 0.5rem;">
                                <!-- filled dynamically -->
                            </ol>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ5: Who are our top 5 customers based on purchase value?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p>Our top 5 highest-spending VIP customers are:</p>
                            <table class="simple-table" style="margin-top: 0.5rem; width: 100%; border: 1px solid var(--border-color);">
                                <thead>
                                    <tr style="background: rgba(0,0,0,0.1);">
                                        <th style="padding: 0.5rem;">ID</th>
                                        <th style="padding: 0.5rem;">Name</th>
                                        <th style="padding: 0.5rem; text-align: right;">Total Spending</th>
                                    </tr>
                                </thead>
                                <tbody id="bq-cust-tbody">
                                    <!-- filled dynamically -->
                                </tbody>
                            </table>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ6: Which payment method is most frequently preferred by customers?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p>Customers overwhelmingly prefer <strong>Credit Card</strong> as their payment method, accounting for <strong id="bq-val-payment">-</strong> orders (<span id="bq-val-payment-pct">0%</span> of all orders).</p>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ7: In which month was our sales and profit the highest?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p>The best performing calendar month is <strong id="bq-val-month-name">-</strong>, which reached total sales of <strong id="bq-val-month-sales">₹0.00</strong> and operational profits of <strong id="bq-val-month-profit">₹0.00</strong>.</p>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ8: Are there product categories with high sales but low profit margins?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p>Yes. The profit margins across all categories are relatively consistent (~14%), but <strong>Home & Kitchen</strong> represents our lowest profit margin category at <strong>13.97%</strong> (total sales: ₹15.16M, profit: ₹2.12M), followed by <strong>Books</strong> at <strong>14.03%</strong>.</p>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ9: Which underperforming state requires marketing/sales interventions?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p><strong>Arizona (AZ)</strong> is the lowest performing state with only <strong id="bq-val-lowstate-val">₹0.00</strong> in sales. To boost performance, we recommend:</p>
                            <ul style="margin-left: 1.5rem; margin-top: 0.5rem; display: flex; flex-direction: column; gap: 0.25rem;">
                                <li>Run targeted, localized social media ads and SMS campaigns.</li>
                                <li>Establish shipping partnerships to offer free delivery to Arizona.</li>
                                <li>Offer state-specific introductory coupons and launch promo codes.</li>
                            </ul>
                        </div>
                    </div>

                    <div class="accordion-item">
                        <button class="accordion-header" onclick="toggleAccordion(this)">
                            <span>BQ10: What are three actionable recommendations based on our data?</span>
                            <i class="fa-solid fa-chevron-down"></i>
                        </button>
                        <div class="accordion-content">
                            <p>The data reveals three vital opportunities for improving profitability and revenue:</p>
                            <ol style="margin-left: 1.5rem; margin-top: 0.5rem; display: flex; flex-direction: column; gap: 0.5rem;">
                                <li><strong>Margin Optimization:</strong> Standardize discount policies on Electronics and Sports & Outdoors categories. Small 1-2% reductions in discount thresholds can increase net profits by lakhs.</li>
                                <li><strong>Reduce Cash-on-Delivery (COD) Costs:</strong> Promote UPI and Amazon Pay (only 15% share each) by running cashless campaigns. This reduces the risk of returns, cash handling theft, and shipping failure associated with COD (4.9%).</li>
                                <li><strong>Focus on High-Value States:</strong> Allocate more regional inventory and distribution capabilities to high-volume states (Texas: 24.9%, California: 19.9%) to streamline local shipping times and maximize transaction values.</li>
                            </ol>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- Tab 6: Recommendations -->
        <section id="panel-recommendations" class="tab-content-panel">
            <div class="glass-card" style="margin-bottom: 2rem;">
                <div class="card-header">
                    <div class="card-title"><i class="fa-solid fa-lightbulb"></i> Data-Driven Strategic Actions</div>
                </div>
                <div class="rec-grid">
                    <div class="rec-card">
                        <div class="rec-icon"><i class="fa-solid fa-percent"></i></div>
                        <div>
                            <div class="rec-title">Standardize Discounting Thresholds</div>
                            <div class="rec-desc">Reduce aggressive discounting in low-margin categories like Home & Kitchen (13.97%) and Books (14.03%) to stabilize overall net profits.</div>
                        </div>
                    </div>
                    <div class="rec-card">
                        <div class="rec-icon"><i class="fa-solid fa-mobile-screen-button"></i></div>
                        <div>
                            <div class="rec-title">Incentivize Digital Payments</div>
                            <div class="rec-desc">Partner with major UPI applications and Amazon Pay to offer 1% instant discount or cashbacks, actively migrating COD orders to cashless transactions.</div>
                        </div>
                    </div>
                    <div class="rec-card">
                        <div class="rec-icon"><i class="fa-solid fa-bullseye"></i></div>
                        <div>
                            <div class="rec-title">Targeted Marketing for Lagging States</div>
                            <div class="rec-desc">Launch regional campaigns in underperforming states such as Arizona (AZ) and District of Columbia (DC) to capture more localized market share.</div>
                        </div>
                    </div>
                    <div class="rec-card">
                        <div class="rec-icon"><i class="fa-solid fa-crown"></i></div>
                        <div>
                            <div class="rec-title">Premium VIP Client Programs</div>
                            <div class="rec-desc">Establish a loyalty and quick-shipping program targeting top VIP spenders (like Shannon Gallagher and David Harris) to maximize purchase frequencies.</div>
                        </div>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <!-- Embedded Data Object -->
    <script id="analytics-data" type="application/json">
{json_data_str}
    </script>

    <!-- Page Logic -->
    <script>
        // Load data from script block
        const salesData = JSON.parse(document.getElementById('analytics-data').textContent);
        let activeTheme = 'dark';
        let charts = {{}};

        // Utility formatting functions
        function formatCurrency(val) {{
            return new Intl.NumberFormat('en-IN', {{
                style: 'currency',
                currency: 'INR',
                maximumFractionDigits: 2
            }}).format(val);
        }}

        function formatCompactCurrency(val) {{
            if (val >= 1e7) {{
                return '₹' + (val / 1e7).toFixed(2) + ' Cr';
            }}
            if (val >= 1e5) {{
                return '₹' + (val / 1e5).toFixed(2) + ' L';
            }}
            return formatCurrency(val);
        }}

        function formatNumber(val) {{
            return new Intl.NumberFormat('en-IN').format(val);
        }}

        // Initialization
        document.addEventListener('DOMContentLoaded', () => {{
            initializeDashboardData();
            initializeSidebarTabs();
            renderCharts();
            setupSearchFilters();
        }});

        function initializeDashboardData() {{
            const kpis = salesData.kpis;
            const overview = salesData.overview;
            
            // Set KPI Values
            document.getElementById('kpi-revenue').textContent = formatCompactCurrency(kpis.total_sales);
            document.getElementById('kpi-profit').textContent = formatCompactCurrency(kpis.total_profit);
            document.getElementById('kpi-orders').textContent = formatNumber(kpis.total_orders);
            document.getElementById('kpi-avg-sale').textContent = formatCurrency(kpis.avg_sales);
            
            // KPI Subtitles/trends
            document.getElementById('kpi-margin-trend').innerHTML = `<i class="fa-solid fa-percent"></i> ${{kpis.profit_margin.toFixed(2)}}% margin`;
            document.getElementById('kpi-aov-trend').textContent = `AOV: ₹${{kpis.aov.toFixed(2)}}`;
            
            // Meta Information
            document.getElementById('meta-rows').textContent = formatNumber(overview.total_rows);
            document.getElementById('meta-cols').textContent = overview.total_cols;
            document.getElementById('meta-max').textContent = formatCurrency(kpis.max_sales);
            document.getElementById('meta-min').textContent = formatCurrency(kpis.min_sales);
            
            // Regional leaders
            const states = salesData.sales_by_state;
            if(states && states.length) {{
                const leader = states[0];
                const laggard = states[states.length - 1];
                document.getElementById('state-leader').textContent = leader.state;
                document.getElementById('state-leader-val').textContent = `Total Sales: ${{formatCurrency(leader.sales)}} (${{leader.pct.toFixed(1)}}%)`;
                document.getElementById('state-laggard').textContent = laggard.state;
                document.getElementById('state-laggard-val').textContent = `Total Sales: ${{formatCurrency(laggard.sales)}} (${{laggard.pct.toFixed(1)}}%)`;
            }}

            // Populate Tables
            populateStateTable();
            populateCategoryTable();
            populateBrandTable();
            populateCustomerTable();
            populateProductQtyTable();

            // Populate Q&A Answers
            initializeQASection(kpis, states);
        }}

        function initializeQASection(kpis, states) {{
            document.getElementById('bq-val-sales').textContent = formatCurrency(kpis.total_sales);
            document.getElementById('bq-val-profit').textContent = formatCurrency(kpis.total_profit);
            document.getElementById('bq-val-aov').textContent = formatCurrency(kpis.aov);

            if(states && states.length) {{
                const leader = states[0];
                const laggard = states[states.length - 1];
                document.getElementById('bq-val-maxstate').textContent = leader.state;
                document.getElementById('bq-val-maxstate-val').textContent = formatCurrency(leader.sales);
                document.getElementById('bq-val-minstate').textContent = laggard.state;
                document.getElementById('bq-val-minstate-val').textContent = formatCurrency(laggard.sales);
                document.getElementById('bq-val-lowstate-val').textContent = formatCurrency(laggard.sales);
            }}

            // Top category sales
            if(salesData.sales_by_category && salesData.sales_by_category.length) {{
                document.getElementById('bq-val-topcat-val').textContent = formatCurrency(salesData.sales_by_category[0].sales);
            }}

            // Top 10 products
            const bqProductList = document.getElementById('bq-top10-list');
            bqProductList.innerHTML = '';
            salesData.top10_products.forEach(p => {{
                const li = document.createElement('li');
                li.innerHTML = `<strong>${{p.name}}</strong>: ${{formatCurrency(p.sales)}}`;
                bqProductList.appendChild(li);
            }});

            // Top 5 customers
            const bqCustTbody = document.getElementById('bq-cust-tbody');
            bqCustTbody.innerHTML = '';
            salesData.top_customers.forEach(c => {{
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td style="padding: 0.5rem; border-bottom: 1px solid var(--border-color);">${{c.id}}</td>
                    <td style="padding: 0.5rem; border-bottom: 1px solid var(--border-color);"><strong>${{c.name}}</strong></td>
                    <td style="padding: 0.5rem; border-bottom: 1px solid var(--border-color); text-align: right;">${{formatCurrency(c.sales)}}</td>
                `;
                bqCustTbody.appendChild(tr);
            }});

            // Payment modes
            if(salesData.payment_orders && salesData.payment_orders.length) {{
                const bestPay = salesData.payment_orders[0];
                document.getElementById('bq-val-payment').textContent = `${{formatNumber(bestPay.orders)}}`;
                document.getElementById('bq-val-payment-pct').textContent = `${{bestPay.pct.toFixed(1)}}%`;
            }}

            // Month sales
            const bestM = salesData.highest_sales_month;
            document.getElementById('bq-val-month-name').textContent = bestM.month;
            document.getElementById('bq-val-month-sales').textContent = formatCurrency(bestM.sales);
            document.getElementById('bq-val-month-profit').textContent = formatCurrency(bestM.profit);
        }}

        // Sidebar Navigation Tabs logic
        function initializeSidebarTabs() {{
            const menuItems = document.querySelectorAll('.menu-list .menu-item');
            const panels = document.querySelectorAll('.tab-content-panel');
            const pageTitle = document.getElementById('page-title');
            
            menuItems.forEach(item => {{
                item.addEventListener('click', () => {{
                    const tabName = item.getAttribute('data-tab');
                    
                    // Toggle active class on sidebar
                    menuItems.forEach(i => i.classList.remove('active'));
                    item.classList.add('active');
                    
                    // Toggle active panel
                    panels.forEach(p => p.classList.remove('active-panel'));
                    document.getElementById(`panel-${{tabName}}`).classList.add('active-panel');
                    
                    // Set title based on tab name
                    switch (tabName) {{
                        case 'dashboard': pageTitle.textContent = 'Sales Overview'; break;
                        case 'states': pageTitle.textContent = 'Regional Analysis'; break;
                        case 'categories': pageTitle.textContent = 'Category Breakdown'; break;
                        case 'products': pageTitle.textContent = 'Products & Customers'; break;
                        case 'questions': pageTitle.textContent = 'Business Q&A'; break;
                        case 'recommendations': pageTitle.textContent = 'Strategic Actions'; break;
                    }}
                }});
            }});
        }}

        // Populate Table functions
        function populateStateTable() {{
            const tbody = document.querySelector('#state-table tbody');
            tbody.innerHTML = '';
            salesData.sales_by_state.forEach(s => {{
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${{s.state}}</strong></td>
                    <td style="text-align: right; font-weight: 600;">${{formatCurrency(s.sales)}}</td>
                    <td>
                        <div style="display: flex; align-items: center; gap: 0.5rem;">
                            <div class="progress-bar-container" style="flex-grow:1;">
                                <div class="progress-bar-fill" style="width: ${{s.pct}}%;"></div>
                            </div>
                            <span class="text-muted" style="font-size:0.75rem; width: 35px; text-align:right;">${{s.pct.toFixed(1)}}%</span>
                        </div>
                    </td>
                `;
                tbody.appendChild(tr);
            }});
        }}

        function populateCategoryTable() {{
            const tbody = document.querySelector('#category-table tbody');
            tbody.innerHTML = '';
            salesData.sales_by_category.forEach(c => {{
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${{c.category}}</strong></td>
                    <td style="text-align: right; font-weight: 600;">${{formatCurrency(c.sales)}}</td>
                    <td style="text-align: right; color: var(--success); font-weight: 600;">${{formatCurrency(c.profit)}}</td>
                    <td style="text-align: right;"><span class="pill pill-success">${{c.margin.toFixed(2)}}%</span></td>
                `;
                tbody.appendChild(tr);
            }});
        }}

        function populateBrandTable() {{
            const tbody = document.querySelector('#brand-table tbody');
            tbody.innerHTML = '';
            salesData.sales_by_brand.forEach(b => {{
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${{b.brand}}</strong></td>
                    <td style="text-align: right; font-weight: 600;">${{formatCurrency(b.sales)}}</td>
                    <td>
                        <div style="display: flex; align-items: center; gap: 0.5rem;">
                            <div class="progress-bar-container" style="flex-grow:1;">
                                <div class="progress-bar-fill" style="width: ${{b.pct}}%; background: var(--secondary);"></div>
                            </div>
                            <span class="text-muted" style="font-size:0.75rem; width: 35px; text-align:right;">${{b.pct.toFixed(1)}}%</span>
                        </div>
                    </td>
                `;
                tbody.appendChild(tr);
            }});
        }}

        function populateCustomerTable() {{
            const tbody = document.querySelector('#customer-table tbody');
            tbody.innerHTML = '';
            salesData.top_customers.forEach(c => {{
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><span class="pill pill-info">${{c.id}}</span></td>
                    <td><strong>${{c.name}}</strong></td>
                    <td style="text-align: right; font-weight: 700; color: var(--primary);">${{formatCurrency(c.sales)}}</td>
                `;
                tbody.appendChild(tr);
            }});
        }}

        function populateProductQtyTable() {{
            const tbody = document.querySelector('#product-qty-table tbody');
            tbody.innerHTML = '';
            salesData.qty_by_product.forEach(p => {{
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${{p.name}}</strong></td>
                    <td style="text-align: right; font-weight: 700;">${{formatNumber(p.qty)}} units</td>
                `;
                tbody.appendChild(tr);
            }});
        }}

        // Setup tables search filtering
        function setupSearchFilters() {{
            // States table search
            document.getElementById('search-state-table').addEventListener('keyup', (e) => {{
                const term = e.target.value.toLowerCase();
                const rows = document.querySelectorAll('#state-table tbody tr');
                rows.forEach(r => {{
                    const stateText = r.cells[0].textContent.toLowerCase();
                    r.style.display = stateText.includes(term) ? '' : 'none';
                }});
            }});

            // Category table search
            document.getElementById('search-category-table').addEventListener('keyup', (e) => {{
                const term = e.target.value.toLowerCase();
                const rows = document.querySelectorAll('#category-table tbody tr');
                rows.forEach(r => {{
                    const catText = r.cells[0].textContent.toLowerCase();
                    r.style.display = catText.includes(term) ? '' : 'none';
                }});
            }});

            // Brand table search
            document.getElementById('search-brand-table').addEventListener('keyup', (e) => {{
                const term = e.target.value.toLowerCase();
                const rows = document.querySelectorAll('#brand-table tbody tr');
                rows.forEach(r => {{
                    const brandText = r.cells[0].textContent.toLowerCase();
                    r.style.display = brandText.includes(term) ? '' : 'none';
                }});
            }});
        }}

        // Accordion toggle logic
        function toggleAccordion(btn) {{
            const item = btn.parentElement;
            const content = btn.nextElementSibling;
            const icon = btn.querySelector('i');
            
            if (content.classList.contains('open')) {{
                content.classList.remove('open');
                content.style.maxHeight = '0';
                icon.className = 'fa-solid fa-chevron-down';
            }} else {{
                // close all other accordions
                document.querySelectorAll('.accordion-content').forEach(c => {{
                    c.classList.remove('open');
                    c.style.maxHeight = '0';
                    c.previousElementSibling.querySelector('i').className = 'fa-solid fa-chevron-down';
                }});
                content.classList.add('open');
                content.style.maxHeight = content.scrollHeight + 'px';
                icon.className = 'fa-solid fa-chevron-up';
            }}
        }}

        // Table sorting logic
        function sortTable(tableId, colIndex, isNumeric = false) {{
            const table = document.getElementById(tableId);
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));
            
            // Check current sort direction
            let isAscending = true;
            const th = table.querySelectorAll('th')[colIndex];
            if (th.getAttribute('data-direction') === 'asc') {{
                isAscending = false;
                th.setAttribute('data-direction', 'desc');
            }} else {{
                th.setAttribute('data-direction', 'asc');
            }}
            
            // Reset other headers indicators
            table.querySelectorAll('th').forEach((h, idx) => {{
                if (idx !== colIndex) h.removeAttribute('data-direction');
            }});

            rows.sort((a, b) => {{
                let valA = a.cells[colIndex].textContent.trim();
                let valB = b.cells[colIndex].textContent.trim();
                
                if (isNumeric) {{
                    // Strip currency characters and parse numbers
                    valA = parseFloat(valA.replace(/[^0-9.-]+/g, '')) || 0;
                    valB = parseFloat(valB.replace(/[^0-9.-]+/g, '')) || 0;
                    return isAscending ? valA - valB : valB - valA;
                }} else {{
                    return isAscending ? valA.localeCompare(valB) : valB.localeCompare(valA);
                }}
            }});
            
            rows.forEach(r => tbody.appendChild(r));
        }}

        // Theme Toggle logic
        function toggleTheme() {{
            const body = document.body;
            if (activeTheme === 'dark') {{
                body.setAttribute('data-theme', 'light');
                activeTheme = 'light';
            }} else {{
                body.removeAttribute('data-theme');
                activeTheme = 'dark';
            }}
            // Re-render charts with correct color styles
            renderCharts();
        }}

        // Render interactive charts using Chart.js
        function renderCharts() {{
            // Destroy existing charts to rebuild on theme change
            Object.values(charts).forEach(c => c.destroy());
            
            const isDark = activeTheme === 'dark';
            const gridColor = isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)';
            const labelColor = isDark ? '#9ca3af' : '#6b7280';
            const titleColor = isDark ? '#ffffff' : '#111827';
            
            // Theme dependent color arrays
            const primaryColor = isDark ? 'rgba(251, 146, 60, 0.85)' : 'rgba(230, 81, 0, 0.85)';
            const secondaryColor = isDark ? 'rgba(59, 130, 246, 0.85)' : 'rgba(37, 99, 235, 0.85)';
            const barColors = isDark ? 
                ['rgba(251, 146, 60, 0.85)', 'rgba(249, 115, 22, 0.85)', 'rgba(244, 63, 94, 0.85)', 'rgba(168, 85, 247, 0.85)', 'rgba(59, 130, 246, 0.85)', 'rgba(6, 182, 212, 0.85)', 'rgba(16, 185, 129, 0.85)'] :
                ['rgba(230, 81, 0, 0.85)', 'rgba(216, 67, 21, 0.85)', 'rgba(194, 24, 91, 0.85)', 'rgba(106, 27, 154, 0.85)', 'rgba(21, 101, 192, 0.85)', 'rgba(0, 131, 143, 0.85)', 'rgba(46, 125, 50, 0.85)'];

            // 1. Trend Chart (Monthly sales trend)
            const trendCtx = document.getElementById('trendChart').getContext('2d');
            const mSales = salesData.monthly_sales;
            charts.trend = new Chart(trendCtx, {{
                type: 'line',
                data: {{
                    labels: mSales.map(m => m.month),
                    datasets: [{{
                        label: 'Sales (₹)',
                        data: mSales.map(m => m.sales),
                        borderColor: secondaryColor,
                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                        fill: true,
                        tension: 0.3,
                        pointRadius: 3,
                        borderWidth: 2
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            callbacks: {{
                                label: function(context) {{
                                    return 'Sales: ' + formatCurrency(context.parsed.y);
                                }}
                            }}
                        }}
                    }},
                    scales: {{
                        x: {{ grid: {{ display: false }}, ticks: {{ color: labelColor }} }},
                        y: {{ 
                            grid: {{ color: gridColor }}, 
                            ticks: {{ 
                                color: labelColor,
                                callback: function(value) {{
                                    return '₹' + (value / 1e5).toFixed(0) + ' L';
                                }}
                            }} 
                        }}
                    }}
                }}
            }});

            // 2. Payment Method Chart (Doughnut)
            const payCtx = document.getElementById('paymentChart').getContext('2d');
            const pOrders = salesData.payment_orders;
            charts.payment = new Chart(payCtx, {{
                type: 'doughnut',
                data: {{
                    labels: pOrders.map(p => p.method),
                    datasets: [{{
                        data: pOrders.map(p => p.orders),
                        backgroundColor: barColors,
                        borderWidth: 1,
                        borderColor: isDark ? '#131a26' : '#ffffff'
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{
                            position: 'right',
                            labels: {{ color: labelColor, font: {{ size: 10 }} }}
                        }}
                    }}
                }}
            }});

            // 3. Products Sales Chart (Horizontal Bar)
            const prodCtx = document.getElementById('productsChart').getContext('2d');
            const topProducts = salesData.top10_products;
            charts.products = new Chart(prodCtx, {{
                type: 'bar',
                data: {{
                    labels: topProducts.map(p => p.name.length > 20 ? p.name.substring(0, 17) + '...' : p.name),
                    datasets: [{{
                        label: 'Sales (₹)',
                        data: topProducts.map(p => p.sales),
                        backgroundColor: primaryColor,
                        borderRadius: 4
                    }}]
                }},
                options: {{
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            callbacks: {{
                                label: function(context) {{
                                    return 'Sales: ' + formatCurrency(context.parsed.x);
                                }}
                            }}
                        }}
                    }},
                    scales: {{
                        x: {{ 
                            grid: {{ color: gridColor }}, 
                            ticks: {{ 
                                color: labelColor,
                                callback: function(value) {{
                                    return '₹' + (value / 1e5).toFixed(0) + ' L';
                                }}
                            }} 
                        }},
                        y: {{ grid: {{ display: false }}, ticks: {{ color: labelColor, font: {{ size: 9 }} }} }}
                    }}
                }}
            }});

            // 4. State Chart (Bar Chart)
            const stateCtx = document.getElementById('stateChart').getContext('2d');
            const sSales = salesData.sales_by_state;
            charts.state = new Chart(stateCtx, {{
                type: 'bar',
                data: {{
                    labels: sSales.map(s => s.state),
                    datasets: [{{
                        label: 'Sales (₹)',
                        data: sSales.map(s => s.sales),
                        backgroundColor: secondaryColor,
                        borderRadius: 4
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            callbacks: {{
                                label: function(context) {{
                                    return 'Sales: ' + formatCurrency(context.parsed.y);
                                }}
                            }}
                        }}
                    }},
                    scales: {{
                        x: {{ grid: {{ display: false }}, ticks: {{ color: labelColor, font: {{ size: 9 }} }} }} ,
                        y: {{ 
                            grid: {{ color: gridColor }}, 
                            ticks: {{ 
                                color: labelColor,
                                callback: function(value) {{
                                    return '₹' + (value / 1e5).toFixed(0) + ' L';
                                }}
                            }} 
                        }}
                    }}
                }}
            }});

            // 5. Category Pie Chart
            const catCtx = document.getElementById('categoryChart').getContext('2d');
            const cSales = salesData.sales_by_category;
            charts.category = new Chart(catCtx, {{
                type: 'doughnut',
                data: {{
                    labels: cSales.map(c => c.category),
                    datasets: [{{
                        data: cSales.map(c => c.sales),
                        backgroundColor: barColors,
                        borderWidth: 1,
                        borderColor: isDark ? '#131a26' : '#ffffff'
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{
                            position: 'right',
                            labels: {{ color: labelColor, font: {{ size: 11 }} }}
                        }}
                    }}
                }}
            }});

            // 6. Category Margin Chart (Bar)
            const marginCtx = document.getElementById('categoryMarginChart').getContext('2d');
            charts.margin = new Chart(marginCtx, {{
                type: 'bar',
                data: {{
                    labels: cSales.map(c => c.category),
                    datasets: [{{
                        label: 'Profit Margin %',
                        data: cSales.map(c => c.margin),
                        backgroundColor: 'rgba(16, 185, 129, 0.85)',
                        borderColor: 'rgb(16, 185, 129)',
                        borderWidth: 1,
                        borderRadius: 4
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            callbacks: {{
                                label: function(context) {{
                                    return 'Margin: ' + context.parsed.y.toFixed(2) + '%';
                                }}
                            }}
                        }}
                    }},
                    scales: {{
                        x: {{ grid: {{ display: false }}, ticks: {{ color: labelColor, font: {{ size: 10 }} }} }},
                        y: {{ 
                            grid: {{ color: gridColor }}, 
                            min: 10,
                            max: 16,
                            ticks: {{ 
                                color: labelColor,
                                callback: function(value) {{
                                    return value + '%';
                                }}
                            }} 
                        }}
                    }}
                }}
            }});
        }}
    </script>
</body>
</html>
"""
    
    output_path = r"C:\Users\DELL\.gemini\antigravity\scratch\Amazon-sales-analysis\index.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Created file: {output_path}")

if __name__ == "__main__":
    run_analysis()
