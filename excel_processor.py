import pandas as pd
import os
from datetime import datetime
import logging
from io import StringIO

class ExcelProcessor:
    def __init__(self, downloads_path, account_manager_file):
        self.downloads_path = downloads_path
        self.account_manager_file = account_manager_file
        self.setup_logging()

    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/processor.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def find_incentive_file(self):
        """Find the latest Incentive*.xls file in downloads folder"""
        try:
            files = []
            for filename in os.listdir(self.downloads_path):
                if filename.lower().startswith('incentive') and filename.lower().endswith(('.xls', '.xlsx')):
                    filepath = os.path.join(self.downloads_path, filename)
                    files.append((filepath, os.path.getmtime(filepath)))

            if not files:
                self.logger.warning("No Incentive files found in downloads folder")
                return None

            # Return the most recent file
            latest_file = max(files, key=lambda x: x[1])[0]
            self.logger.info(f"Found incentive file: {latest_file}")
            return latest_file

        except Exception as e:
            self.logger.error(f"Error finding incentive file: {str(e)}")
            return None

    def process_incentive_data(self, file_path):
        """Process the incentive Excel file and find ASINs where Buybox Price > Best Deal Offer"""
        try:
            # Read the file - handle both Excel formats and HTML tables
            self.logger.info(f"Attempting to read file: {file_path}")
            df = None

            # First check if it's actually an HTML file disguised as Excel
            with open(file_path, 'r', encoding='utf-8') as f:
                first_line = f.readline().strip().lower()

            if first_line.startswith('<html') or '<html' in first_line:
                self.logger.info("File appears to be HTML format, attempting HTML table parsing")
                try:
                    # Read HTML table
                    html_tables = pd.read_html(file_path)
                    if html_tables:
                        df = html_tables[0]  # Take the first table
                        self.logger.info(f"Successfully read HTML table")

                        # Fix column names - use first row as header
                        if len(df) > 0:
                            # Use the first row as column names, skip the first column (checkboxes)
                            new_columns = df.iloc[0, 1:].values  # Skip first column, use first row
                            df = df.iloc[1:, 1:]  # Skip first row and first column
                            df.columns = new_columns
                            df = df.reset_index(drop=True)
                            self.logger.info(f"Fixed column names from HTML header row")
                    else:
                        raise Exception("No tables found in HTML file")
                except Exception as e:
                    self.logger.error(f"Failed to read HTML table: {str(e)}")
                    raise Exception(f"Could not parse HTML file: {str(e)}")
            else:
                # Try different Excel engines and methods
                engines_to_try = ['xlrd', 'openpyxl', None]

                for engine in engines_to_try:
                    try:
                        if engine:
                            df = pd.read_excel(file_path, engine=engine)
                        else:
                            df = pd.read_excel(file_path)
                        self.logger.info(f"Successfully read file using engine: {engine}")
                        break
                    except Exception as e:
                        self.logger.warning(f"Failed to read with engine {engine}: {str(e)}")
                        continue

            if df is None:
                raise Exception("Could not read file with any available method")
            self.logger.info(f"Loaded {len(df)} rows from {file_path}")

            # Print column names for debugging
            self.logger.info(f"Columns found: {list(df.columns)}")

            # Clean column names (remove extra spaces)
            df.columns = df.columns.str.strip()

            # Convert price columns to numeric, handling any formatting issues
            price_columns = ['Buybox Price', 'Best Deal - Offer']
            for col in price_columns:
                if col in df.columns:
                    # Remove currency symbols and convert to float
                    df[col] = df[col].astype(str).str.replace('₹', '').str.replace(',', '').str.replace('Rs', '').str.strip()
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            # Filter ASINs where Buybox Price > Best Deal Offer
            condition = (df['Buybox Price'] > df['Best Deal - Offer']) & (df['Best Deal - Offer'].notna())
            filtered_df = df[condition].copy()

            self.logger.info(f"Found {len(filtered_df)} ASINs where Buybox Price > Best Deal Offer")

            # Select required columns
            result_columns = ['ASIN', 'Buybox Price', 'Best Deal Offered By', 'Best Deal - Offer']
            result_df = filtered_df[result_columns].copy()

            return result_df

        except Exception as e:
            self.logger.error(f"Error processing incentive data: {str(e)}")
            return None

    def load_account_managers(self):
        """Load account manager mapping from Excel file"""
        try:
            if not os.path.exists(self.account_manager_file):
                self.logger.error(f"Account manager file not found: {self.account_manager_file}")
                return None

            am_df = pd.read_excel(self.account_manager_file)
            self.logger.info(f"Loaded account manager data: {len(am_df)} records")

            # Assuming columns are: ASIN, Account_Manager, Phone_Number, Brand
            # You can adjust column names based on your actual file
            return am_df

        except Exception as e:
            self.logger.error(f"Error loading account managers: {str(e)}")
            return None

    def merge_with_account_managers(self, asin_df, am_df):
        """Perform VLOOKUP equivalent - merge ASIN data with account managers"""
        try:
            # Merge the dataframes on ASIN
            merged_df = pd.merge(asin_df, am_df, on='ASIN', how='inner')
            self.logger.info(f"Merged data: {len(merged_df)} ASINs matched with account managers")

            return merged_df

        except Exception as e:
            self.logger.error(f"Error merging data: {str(e)}")
            return None

    def process_complete_workflow(self):
        """Run the complete processing workflow"""
        # Step 1: Find incentive file
        incentive_file = self.find_incentive_file()
        if not incentive_file:
            return None

        # Step 2: Process incentive data
        asin_data = self.process_incentive_data(incentive_file)
        if asin_data is None or asin_data.empty:
            self.logger.info("No ASINs found matching criteria")
            return None

        # Step 3: Load account managers
        am_data = self.load_account_managers()
        if am_data is None:
            return None

        # Step 4: Merge data
        final_data = self.merge_with_account_managers(asin_data, am_data)

        return final_data