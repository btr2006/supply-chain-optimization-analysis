"""
Launcher Script for Supply Chain Optimization & Demand Forecasting Dashboard.
"""

import sys
import subprocess
from pathlib import Path


def main():
    dashboard_path = Path(__file__).resolve().parent / "dashboard" / "app.py"
    if not dashboard_path.exists():
        print(f"Error: Dashboard entry point not found at {dashboard_path}")
        sys.exit(1)

    print(f"Launching Streamlit Dashboard from {dashboard_path}...")
    cmd = [sys.executable, "-m", "streamlit", "run", str(dashboard_path)]
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\nDashboard server stopped.")


if __name__ == "__main__":
    main()
