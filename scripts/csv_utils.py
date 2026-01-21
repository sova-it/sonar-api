import pandas as pd
import os

def convert_xlsx_to_csv(xlsx_path, csv_path=None):
    """
    Converts a .xlsx file to a .csv file using pandas, reads the Excel file, 
    and saves it as a .csv file in the same folder unless a different output path is given
    """
    # Make sure file exists
    if not os.path.exists(xlsx_path):
        raise FileNotFoundError(f"File not found: {xlsx_path}")

    # Read xlsx file
    try:
        df = pd.read_excel(xlsx_path, engine='openpyxl')
    except Exception as e:
        raise RuntimeError(f"Error reading xlsx file: {e}")

    # Determine output path
    if csv_path is None:
        base = os.path.splitext(xlsx_path)[0]
        csv_path = f"{base}.csv"

    # Convert and save
    df.to_csv(csv_path, index=False)

    print(f"File converted '{xlsx_path}' → '{csv_path}'")
    return csv_path

def read_csv_to_records(csv_path):
    """
    Reads a .csv file and returns a list of dictionaries, it converts each row into a dict.
    """
    df = pd.read_csv(csv_path)
    records = df.to_dict(orient='records')
    return records

def extract_games_and_categories(records):
    """
    This is just an example of how we would take the dicts and filter what we need to plug into
    the DB, in this case games/categories.
    """
    events = [
        {"game_name": r["Game Name"], "category": r["Category"]}
        for r in records
        if "Game Name" in r and "Category" in r
    ]
    return events
