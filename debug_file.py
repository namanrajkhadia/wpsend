import pandas as pd

# Debug the HTML file structure
file_path = r"C:\Users\khadiana\Downloads\Incentive (8).xls"

try:
    html_tables = pd.read_html(file_path)
    print(f"Found {len(html_tables)} tables")

    for i, table in enumerate(html_tables):
        print(f"\nTable {i}:")
        print(f"Shape: {table.shape}")
        print(f"Columns: {list(table.columns)}")
        print("First few rows:")
        print(table.head())
        print("\nColumn data types:")
        print(table.dtypes)

except Exception as e:
    print(f"Error: {e}")