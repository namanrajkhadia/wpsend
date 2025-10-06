import pandas as pd
import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from excel_processor import ExcelProcessor

# Create processor
processor = ExcelProcessor(r"C:\Users\khadiana\Downloads", "account_managers.xlsx")

# Process the incentive data
incentive_file = processor.find_incentive_file()
if incentive_file:
    print(f"Processing file: {incentive_file}")
    asin_data = processor.process_incentive_data(incentive_file)

    if asin_data is not None and not asin_data.empty:
        print("\n=== FOUND ASINs ===")
        print(asin_data)
        print(f"\nASIN in incentive file: {asin_data['ASIN'].iloc[0]}")

    # Check account managers file
    am_data = processor.load_account_managers()
    if am_data is not None:
        print("\n=== ACCOUNT MANAGERS ===")
        print(am_data)
        print(f"\nASINs in account manager file: {list(am_data['ASIN'])}")
else:
    print("No incentive file found")