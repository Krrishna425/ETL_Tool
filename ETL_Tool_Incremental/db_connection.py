# db_connection.py
from dotenv import load_dotenv
from sqlalchemy import create_engine
import os, urllib

def get_engine():
    """
    Returns a SQLAlchemy Engine connected to the SQL Server database.
    """
    # Load credentials from .env file
    load_dotenv()

    server = os.getenv("DB_SERVER")
    database = os.getenv("DB_NAME")
    username = os.getenv("DB_USER")
    password = os.getenv("DB_PASS")

    # Build connection string
    connection_string = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={username};"
        f"PWD={password};"
        "Encrypt=no;TrustServerCertificate=yes;"
    )

    connection_uri = f"mssql+pyodbc:///?odbc_connect={urllib.parse.quote_plus(connection_string)}"

    # Create and return engine
    engine = create_engine(connection_uri, fast_executemany=True)
    return engine
