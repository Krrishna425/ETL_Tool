import pandas as pd
from db_connection import get_engine
from sqlalchemy import text

engine = get_engine()
#Commenting because of an error. Manually created the table in the database.
# with engine.connect() as conn:
#     conn.execute(text("""IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'ETL_Checkpoint')
#         BEGIN
#             CREATE TABLE ETL_Checkpoint (
#                 file_name NVARCHAR(255) PRIMARY KEY,
#                 last_processed_id NVARCHAR(255)
#             );
#         END"""))   
#     conn.commit()



# df = pd.DataFrame(data=[('customer.csv', None), ('product.csv', None), ('sales.csv', None)], columns=['file_name', 'last_processed_id'])

# df.to_sql('ETL_Checkpoint', con=engine, if_exists='append', index=False)

def get_last_id(file_name):

    query = text("SELECT last_processed_id FROM dbo.ETL_Checkpoint WHERE file_name = :f")
    with engine.connect() as conn:
        result = conn.execute(query, {"f": file_name}).fetchone()
    return int(result[0]) if result else 0  # Return 0 if never processed

    # else:
    #     query = text("SELECT last_processed_id FROM dbo.ETL_Checkpoint WHERE file_name = :f")
    #     with engine.connect() as conn:
    #         result = conn.execute(query, {"f": file_name}).fetchone()
    #     return result[0] if result else 0  # Return 0 if never processed

#print(type(get_last_id("sales")))

# def get_last_id(file_name):
#     query = text("SELECT last_processed_id FROM dbo.ETL_Checkpoint WHERE Filename = :f")
#     with engine.connect() as conn:
#         result = conn.execute(query, {"f": file_name}).fetchone()
    
#     # If no row found or no value stored, return 0
#     if not result or result[0] is None or result[0] == '':
#         return 0
    
#     # Convert appropriately based on file name
#     if file_name == "sales":
#         try:
#             return int(result[0])  # ✅ safely convert to integer
#         except ValueError:
#             return 0
#     else:
#         # customers / products likely have string IDs
#         return str(result[0])



# -------------------------
# Update checkpoint
# -------------------------
def update_last_id(file_name, last_id):
    with engine.begin() as conn:
        conn.execute(
            text("""
                MERGE dbo.ETL_Checkpoint AS target
                USING (SELECT :f AS file_name, :id AS last_processed_id) AS source
                ON target.file_name = source.file_name
                WHEN MATCHED THEN 
                    UPDATE SET last_processed_id = source.last_processed_id
                WHEN NOT MATCHED THEN 
                    INSERT (file_name, last_processed_id)
                    VALUES (source.file_name, source.last_processed_id);
            """),
            {"f": file_name, "id": last_id}
        )
