import pandas as pd

def read_csv(file_path):
    """Reads a CSV or Excel file and groups data by node type."""
    # Read file based on extension
    if file_path.endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_path)
    elif file_path.endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")
    return df
    

