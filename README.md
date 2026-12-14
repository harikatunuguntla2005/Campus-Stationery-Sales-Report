
# Campus Stationery Sales Report

## 1. Project Description

This project analyzes synthetic campus stationery sales data using Python and Pandas.

The main objective is to clean sales records, identify invalid data, calculate revenue and generate regional and category-wise sales summaries.

## 2. Technologies Used

- Python
- Pandas
- CSV files
- VS Code

## 3. Project Structure

Campus_Stationery_Sales_Report/
- raw_orders.csv
- products.csv
- prepare.py
- README.md
- outputs/
  - clean_orders.csv
  - rejected_orders.csv
  - region_category_summary.csv
  - profile.txt
  - report.txt

## 4. Dataset Description

One row represents one order.

Columns:
- order_id: Unique order identifier
- product_code: Product identifier
- region: Sales region
- quantity: Number of items ordered
- unit_price: Price per item in rupees

The products.csv file contains product codes, product names and categories.

## 5. Data Cleaning Rules

1. Remove exact duplicate records.
2. Reject missing order IDs.
3. Reject conflicting order IDs.
4. Quantity must be a positive whole number.
5. Unit price must be a positive whole-rupee amount.
6. Unknown product codes are rejected.
7. Missing regions are replaced with Unknown.
8. Valid orders with unknown regions are retained.

## 6. Prerequisites

- Python 3
- Pandas library
- VS Code or another Python editor

Install Pandas:

pip install pandas

## 7. Execution Instructions

1. Download or copy the complete project folder.
2. Open the folder in VS Code.
3. Open the terminal.
4. Install Pandas if it is not already installed.
5. Run:

python prepare.py

6. Check the generated files inside the outputs folder.

No internet connection is required after Python and Pandas are installed.

## 8. Output Files

- clean_orders.csv: Validated orders with calculated revenue.
- rejected_orders.csv: Rejected records with reasons.
- region_category_summary.csv: Regional and category-wise revenue.
- profile.txt: Dataset quality profile.
- report.txt: Final sales findings.

## 9. Sample Findings

- Books generated the highest category revenue of Rs. 680.
- North generated the highest regional revenue of Rs. 600.
- Total accepted revenue was Rs. 1530.
- One exact duplicate was removed.
- Missing regions were retained as Unknown.

## 10. Limitations

The dataset contains synthetic sales records and does not represent actual shop sales.

Orders with unknown regions cannot be assigned to a known region.

The analysis describes observed sales only and does not estimate future demand.
