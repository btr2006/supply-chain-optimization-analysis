"""
Data Ingestion Module for Supply Chain Optimization System.
Handles safe CSV ingestion and dataset loading.
"""

import os
import pandas as pd
from pathlib import Path
from typing import Dict, Optional, Tuple
from config.settings import SAMPLE_DATA_DIR, REQUIRED_COLUMNS


class DataIngestion:
    """Class responsible for loading CSV files into structured DataFrames."""

    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = Path(data_dir) if data_dir else SAMPLE_DATA_DIR

    def load_single_csv(self, filename: str) -> pd.DataFrame:
        """Loads a single CSV file safely."""
        filepath = self.data_dir / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Dataset file not found at {filepath}")
        
        try:
            df = pd.read_csv(filepath)
            return df
        except Exception as e:
            raise IOError(f"Error reading CSV file '{filename}': {str(e)}")

    def load_all_datasets(self) -> Tuple[Dict[str, pd.DataFrame], Dict[str, str]]:
        """
        Loads all four required supply chain datasets: orders, inventory, suppliers, shipments.
        Returns a dictionary of DataFrames and an ingestion status report.
        """
        datasets = {}
        status = {}
        
        files_map = {
            "orders": "orders.csv",
            "inventory": "inventory.csv",
            "suppliers": "suppliers.csv",
            "shipments": "shipments.csv"
        }

        for key, filename in files_map.items():
            filepath = self.data_dir / filename
            if filepath.exists():
                try:
                    df = pd.read_csv(filepath)
                    datasets[key] = df
                    status[key] = f"SUCCESS: Loaded {len(df)} rows from {filename}"
                except Exception as e:
                    datasets[key] = pd.DataFrame()
                    status[key] = f"ERROR: Failed to load {filename} - {str(e)}"
            else:
                datasets[key] = pd.DataFrame()
                status[key] = f"WARNING: File {filename} does not exist in {self.data_dir}"

        return datasets, status


def load_dataset_from_uploaded_files(uploaded_files_dict: Dict[str, any]) -> Dict[str, pd.DataFrame]:
    """
    Parses user uploaded CSV files (e.g., from Streamlit file_uploader).
    """
    datasets = {}
    for key in ["orders", "inventory", "suppliers", "shipments"]:
        if key in uploaded_files_dict and uploaded_files_dict[key] is not None:
            try:
                datasets[key] = pd.read_csv(uploaded_files_dict[key])
            except Exception as e:
                datasets[key] = pd.DataFrame()
        else:
            datasets[key] = pd.DataFrame()
    return datasets
