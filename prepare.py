
import pandas as pd
from pathlib import Path

# ---------------------------------------
# STEP 1: DEFINE FILE LOCATIONS
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# ---------------------------------------
# STEP 2: LOAD INPUT DATA
# ---------------------------------------

orders = pd.read_csv(BASE_DIR / "raw_orders.csv")
products = pd.read_csv(BASE_DIR / "products.csv")

print("Original data loaded successfully!")
print("Total input rows:", len(orders))

# ---------------------------------------
# STEP 3: INSPECT AND PROFILE DATA
# ---------------------------------------

profile = []

profile.append("CAMPUS STATIONERY DATA PROFILE")
profile.append("--------------------------------")
profile.append(f"Input rows: {len(orders)}")
profile.append(f"Input columns: {len(orders.columns)}")
profile.append("\nColumn data types:")
profile.append(orders.dtypes.to_string())

profile.append("\nMissing values:")
profile.append(orders.isnull().sum().to_string())

profile.append(
    f"\nExact duplicate rows: {orders.duplicated().sum()}"
)

profile.append(
    f"\nRepeated order IDs: "
    f"{orders['order_id'].duplicated().sum()}"
)

# Preserve the original input and work on a copy.
data = orders.copy()

# ---------------------------------------
# STEP 4: REMOVE EXACT DUPLICATES
# ---------------------------------------

exact_duplicates = data.duplicated(keep="first")
duplicate_count = int(exact_duplicates.sum())

data = data.drop_duplicates().copy()

# ---------------------------------------
# STEP 5: VALIDATE DATA
# ---------------------------------------

# Convert quantity and price into numbers.
data["quantity"] = pd.to_numeric(
    data["quantity"], errors="coerce"
)

data["unit_price"] = pd.to_numeric(
    data["unit_price"], errors="coerce"
)

# Find order IDs having conflicting records.
conflict_ids = data[
    data["order_id"].notna()
    & data["order_id"].duplicated(keep=False)
]["order_id"].unique()

# Store rejected records and reasons.
rejected_parts = []

conflicting = data[data["order_id"].isin(conflict_ids)].copy()

if not conflicting.empty:
    conflicting["rejection_reason"] = (
        "Conflicting duplicate order ID"
    )
    rejected_parts.append(conflicting)

# Exclude conflicting records from further processing.
data = data[~data["order_id"].isin(conflict_ids)].copy()

# Check remaining records.
reasons = pd.Series("", index=data.index, dtype="object")

def add_reason(mask, message):
    global reasons
    reasons.loc[mask] = reasons.loc[mask].apply(
        lambda old: old + "; " + message if old else message
    )

add_reason(
    data["order_id"].isna(),
    "Missing order ID"
)

add_reason(
    data["product_code"].isna(),
    "Missing product code"
)

add_reason(
    data["quantity"].isna(),
    "Quantity is missing or not numeric"
)

add_reason(
    data["quantity"].notna() & (
        (data["quantity"] <= 0)
        | (data["quantity"] % 1 != 0)
    ),
    "Quantity must be a positive whole number"
)

add_reason(
    data["unit_price"].isna(),
    "Price is missing or not numeric"
)

add_reason(
    data["unit_price"].notna() & (
        (data["unit_price"] <= 0)
        | (data["unit_price"] % 1 != 0)
    ),
    "Price must be a positive whole-rupee amount"
)

# Check product codes against the lookup.
valid_product_codes = products["product_code"].dropna()

add_reason(
    ~data["product_code"].isin(valid_product_codes),
    "Unknown product code"
)

# Separate accepted and rejected rows.
invalid_mask = reasons != ""

invalid_orders = data[invalid_mask].copy()
invalid_orders["rejection_reason"] = reasons[invalid_mask]

if not invalid_orders.empty:
    rejected_parts.append(invalid_orders)

clean = data[~invalid_mask].copy()

# Missing regions are accepted as Unknown.
clean["region"] = clean["region"].fillna("Unknown")

# ---------------------------------------
# STEP 6: MERGE PRODUCT LOOKUP
# ---------------------------------------

clean = clean.merge(
    products,
    on="product_code",
    how="left",
    validate="many_to_one"
)

# ---------------------------------------
# STEP 7: CALCULATE REVENUE
# ---------------------------------------

clean["revenue"] = clean["quantity"] * clean["unit_price"]

# ---------------------------------------
# STEP 8: CREATE REGION-CATEGORY SUMMARY
# ---------------------------------------

summary = (
    clean.groupby(["region", "category"], as_index=False)
    .agg(
        total_quantity=("quantity", "sum"),
        total_revenue=("revenue", "sum"),
        total_orders=("order_id", "count")
    )
)

# Verify that summary revenue matches detail revenue.
detail_total = clean["revenue"].sum()
summary_total = summary["total_revenue"].sum()

assert detail_total == summary_total, "Revenue does not reconcile!"

# Verify that clean order IDs are unique.
assert clean["order_id"].is_unique, "Duplicate IDs in clean data!"

# ---------------------------------------
# STEP 9: SAVE OUTPUT FILES
# ---------------------------------------

rejected = pd.concat(rejected_parts, ignore_index=True)

clean.to_csv(
    OUTPUT_DIR / "clean_orders.csv",
    index=False
)

rejected.to_csv(
    OUTPUT_DIR / "rejected_orders.csv",
    index=False
)

summary.to_csv(
    OUTPUT_DIR / "region_category_summary.csv",
    index=False
)

# ---------------------------------------
# STEP 10: SAVE PROFILE REPORT
# ---------------------------------------

profile.append(f"\nExact duplicates removed: {duplicate_count}")
profile.append(f"Conflicting records rejected: {len(conflicting)}")
profile.append(f"Accepted orders: {len(clean)}")
profile.append(f"Rejected records: {len(rejected)}")
profile.append(f"Missing regions: {orders['region'].isna().sum()}")

profile.append("\nQuality findings:")
profile.append("1. Exact duplicate records were found.")
profile.append("2. Some orders have missing regions.")
profile.append("3. Invalid quantities and unknown products were found.")

profile.append(f"\nAccepted revenue: Rs. {detail_total}")

with open(OUTPUT_DIR / "profile.txt", "w") as file:
    file.write("\n".join(profile))

# ---------------------------------------
# STEP 11: CREATE WRITTEN REPORT
# ---------------------------------------

category_totals = (
    clean.groupby("category")["revenue"].sum()
    .sort_values(ascending=False)
)

region_totals = (
    clean.groupby("region")["revenue"].sum()
    .sort_values(ascending=False)
)

report = [
    "CAMPUS STATIONERY SALES REPORT",
    "--------------------------------",
    f"Original input rows: {len(orders)}",
    f"Exact duplicates removed: {duplicate_count}",
    f"Accepted orders: {len(clean)}",
    f"Rejected records: {len(rejected)}",
    f"Total accepted revenue: Rs. {detail_total}",
    "",
    "CATEGORY REVENUE:",
    category_totals.to_string(),
    "",
    "REGION REVENUE:",
    region_totals.to_string(),
    "",
    "FINDINGS:",
    f"Highest revenue category: {category_totals.idxmax()}",
    f"Revenue: Rs. {category_totals.max()}",
    "",
    f"Highest revenue region: {region_totals.idxmax()}",
    f"Revenue: Rs. {region_totals.max()}",
    "",
    "LIMITATION:",
    "Orders with unknown regions cannot be assigned to a known region.",
    "These results describe observed synthetic sales, not estimated demand."
]

with open(OUTPUT_DIR / "report.txt", "w") as file:
    file.write("\n".join(report))

# ---------------------------------------
# STEP 12: TEST EDGE CASES
# ---------------------------------------

assert (clean["region"] == "Unknown").any()
assert "positive whole number" in " ".join(
    rejected["rejection_reason"].astype(str)
)
assert "Conflicting duplicate order ID" in " ".join(
    rejected["rejection_reason"].astype(str)
)

print("\nAll processing and validation completed!")
print("Accepted orders:", len(clean))
print("Rejected records:", len(rejected))
print("Total revenue: Rs.", detail_total)
print("\nFiles saved successfully in outputs folder.")
