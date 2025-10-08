import pandas as pd
from db_connection import get_engine
from sqlalchemy import text
from updateCheckPoint import get_last_id, update_last_id

engine = get_engine()

last_sales_id = get_last_id("sales")
sales = pd.read_csv("sales.csv")
sales["order_id"] = sales["order_id"].astype(str)
#new_sales = sales[sales["order_id"] > last_sales_id]

if last_sales_id is None or pd.isna(last_sales_id):
    # No previous checkpoint → read all rows
    new_sales = sales.copy()
else:
    # Filter only new rows
    new_sales = sales[sales["order_id"] > last_sales_id]

last_cust_id = get_last_id("customers")
customers = pd.read_csv("customers.csv")
customers["customer_id"] = customers["customer_id"].astype(str)
if last_cust_id is None or pd.isna(last_cust_id):
    new_customers = customers.copy()
else:
    new_customers = customers[customers["customer_id"] > last_cust_id]

last_prod_id = get_last_id("products")
products = pd.read_csv("products.csv")
products["product_id"] = products["product_id"].astype(str)
if last_prod_id is None or pd.isna(last_prod_id):
    new_products = products.copy()
else:
    new_products = products[products["product_id"] > last_prod_id]
product_sales_df = pd.merge(new_sales, new_products, on='product_id', how='outer')
all_df = pd.merge(product_sales_df, new_customers, on='customer_id', how='outer')
all_df = all_df[[
    "order_id", "customer_id", "customer_name", "customer_city",
    "product_id", "product_name", "category", "price",
    "quantity", "discount", "total_amount"
]]
all_df = all_df.sort_values(by="order_id")


all_df['quantity'] = all_df['quantity'].fillna(0)
all_df['discount'] = all_df['discount'].fillna(0)
all_df['total_amount'] = all_df['total_amount'].fillna(0)

# 1️⃣ Create SQLAlchemy engine
engine = get_engine()

# 2️⃣ Push merged data to table 'DataDump'
all_df.to_sql(
    name="DataDump",       # SQL table name
    con=engine,            # SQLAlchemy engine
    if_exists="append",    # create table if it doesn't exist, otherwise append
    index=False,           # do not write DataFrame index as a column
    schema="dbo",          # default schema for SQL Server
    chunksize=1000         # optional, improves performance for large data
)

# 3️⃣ Update checkpoints in SQL Table

if not new_sales.empty:
    update_last_id("sales", new_sales["order_id"].max())
if not new_customers.empty:
    update_last_id("customers", new_customers["customer_id"].max())
if not new_products.empty:
    update_last_id("products", new_products["product_id"].max())