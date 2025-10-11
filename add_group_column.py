#!/usr/bin/env python3
"""
Helper script to add Group_Name column to existing account_managers.xlsx file
This is optional - only needed if you want to specify groups per-ASIN instead of using config.py mappings
"""

import pandas as pd
import os
import sys
from datetime import datetime

def add_group_column():
    """Add Group_Name column to account_managers.xlsx if it doesn't exist"""

    file_path = 'account_managers.xlsx'

    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found!")
        print("Please make sure the file exists in the current directory")
        return False

    print("=" * 60)
    print("Add Group_Name Column to Account Managers File")
    print("=" * 60)
    print()

    # Read the file
    try:
        df = pd.read_excel(file_path)
        print(f"✓ Loaded {len(df)} records from {file_path}")
        print(f"Current columns: {list(df.columns)}")
        print()
    except Exception as e:
        print(f"✗ Error reading file: {str(e)}")
        return False

    # Check if Group_Name already exists
    if 'Group_Name' in df.columns:
        print("✓ Group_Name column already exists!")
        print("\nCurrent group assignments:")
        group_summary = df.groupby('Group_Name').size()
        for group, count in group_summary.items():
            if pd.isna(group) or group == '':
                print(f"  • No group assigned: {count} ASINs")
            else:
                print(f"  • {group}: {count} ASINs")
        print()

        response = input("Do you want to continue anyway? (y/n): ").strip().lower()
        if response != 'y':
            print("Operation cancelled")
            return False
    else:
        # Add Group_Name column with empty values
        df['Group_Name'] = ''
        print("✓ Added Group_Name column with empty values")
        print()

    # Create backup
    backup_file = f'account_managers_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    try:
        df_original = pd.read_excel(file_path)
        df_original.to_excel(backup_file, index=False)
        print(f"✓ Created backup: {backup_file}")
    except Exception as e:
        print(f"Warning: Could not create backup: {str(e)}")
        response = input("Continue without backup? (y/n): ").strip().lower()
        if response != 'y':
            print("Operation cancelled")
            return False

    # Show preview
    print("\nPreview of updated data:")
    print("-" * 60)
    print(df.head())
    print("-" * 60)
    print()

    # Confirm save
    response = input("Save changes to account_managers.xlsx? (y/n): ").strip().lower()

    if response == 'y':
        try:
            df.to_excel(file_path, index=False)
            print(f"\n✓ Successfully updated {file_path}")
            print("\nNext steps:")
            print("  1. Open account_managers.xlsx in Excel")
            print("  2. Fill in Group_Name column for ASINs you want to send to groups")
            print("  3. Leave Group_Name empty to use config.py GROUP_MAPPINGS instead")
            print("  4. Or leave Group_Name empty to send to individual phone numbers")
            print()
            print("Note: Priority order for messaging:")
            print("  1. If Group_Name is filled → Send to that specific group")
            print("  2. If Brand is in GROUP_MAPPINGS → Send to mapped group")
            print("  3. Otherwise → Send to Phone_Number")
            return True
        except Exception as e:
            print(f"\n✗ Error saving file: {str(e)}")
            return False
    else:
        print("Changes not saved")
        return False

def show_usage():
    """Show usage information"""
    print("""
    Add Group_Name Column Helper
    =============================

    This script adds a Group_Name column to your account_managers.xlsx file.

    The Group_Name column is OPTIONAL and provides per-ASIN group control:

    • Fill Group_Name: Message sent to that specific WhatsApp group
    • Leave empty: Uses Brand → Group mapping from config.py
    • No mapping found: Falls back to individual Phone_Number

    Example usage in Excel after running this script:

    ASIN        | Brand  | Phone       | Group_Name
    ------------|--------|-------------|------------------
    B09ABC123   | Sony   | +9198765... | Sony VIP Group   (uses specific group)
    B09DEF456   | Sony   | +9198765... |                  (uses config.py mapping)
    B09GHI789   | LG     | +9198776... | LG Team          (uses specific group)

    Most users should use config.py GROUP_MAPPINGS instead of this column.
    This column is only needed for ASIN-specific group overrides.
    """)

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        show_usage()
        return

    success = add_group_column()

    if success:
        print("\n✓ Operation completed successfully!")
    else:
        print("\n✗ Operation failed or cancelled")

if __name__ == "__main__":
    main()
