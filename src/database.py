"""
SQLite Database Layer for Supply Chain Data Persistence and Analytical Queries.
"""

import sqlite3
import pandas as pd
from pathlib import Path
from typing import Dict, Optional
from config.settings import DB_PATH


class DatabaseManager:
    """Manages SQLite database storage and analytical SQL queries."""

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def get_connection(self) -> sqlite3.Connection:
        """Returns SQLite database connection."""
        return sqlite3.connect(self.db_path)

    def save_datasets(self, datasets: Dict[str, pd.DataFrame]) -> None:
        """Saves DataFrames into SQLite tables, replacing existing contents."""
        with self.get_connection() as conn:
            for table_name, df in datasets.items():
                if not df.empty:
                    df_to_save = df.copy()
                    # Convert Datetime objects to string for SQLite compatibility
                    for col in df_to_save.select_dtypes(include=['datetime64', 'datetime64[ns]']).columns:
                        df_to_save[col] = df_to_save[col].dt.strftime('%Y-%m-%d')
                    df_to_save.to_sql(table_name, conn, if_exists="replace", index=False)

    def execute_query(self, query: str, params: Optional[tuple] = None) -> pd.DataFrame:
        """Executes custom SQL query and returns results as DataFrame."""
        with self.get_connection() as conn:
            return pd.read_sql_query(query, conn, params=params)

    def fetch_all_orders(self) -> pd.DataFrame:
        """Fetches orders table from SQLite."""
        return self.execute_query("SELECT * FROM orders")

    def fetch_inventory(self) -> pd.DataFrame:
        """Fetches inventory table from SQLite."""
        return self.execute_query("SELECT * FROM inventory")

    def fetch_suppliers(self) -> pd.DataFrame:
        """Fetches suppliers table from SQLite."""
        return self.execute_query("SELECT * FROM suppliers")

    def fetch_shipments(self) -> pd.DataFrame:
        """Fetches shipments table from SQLite."""
        return self.execute_query("SELECT * FROM shipments")
