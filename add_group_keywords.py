#!/usr/bin/env python3
"""
Helper script to add Group_Keywords column to existing account_managers.xlsx file
"""

import pandas as pd
import os
import sys
from datetime import datetime

def add_group_keywords_column():
    """Add Group_Keywords column to account_managers.xlsx"""

    file_path = 'account_managers.xlsx'

    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found!")
        print("Please make sure the file exists in the current directory")
        return False

    print("=" * 70)
    print("Add Group_Keywords Column to Account Managers File")
    print("=" * 70)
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

    # Check if Group_Keywords already exists
    if 'Group_Keywords' in df.columns:
        print("✓ Group_Keywords column already exists!")
        print()

        # Show summary
        filled_count = df['Group_Keywords'].notna().sum()
        empty_count = len(df) - filled_count
        print(f"Status:")
        print(f"  • With group keywords: {filled_count} ASINs")
        print(f"  • Without group keywords (will use phone): {empty_count} ASINs")
        print()

        if filled_count > 0:
            print("Current group keyword assignments:")
            unique_keywords = df[df['Group_Keywords'].notna()]['Group_Keywords'].unique()
            for kw in unique_keywords:
                count = len(df[df['Group_Keywords'] == kw])
                brand = df[df['Group_Keywords'] == kw]['Brand'].iloc[0] if 'Brand' in df.columns else 'N/A'
                print(f"  • '{kw}' (Brand: {brand}): {count} ASINs")
        print()

        response = input("Group_Keywords column exists. Do you want to continue anyway? (y/n): ").strip().lower()
        if response != 'y':
            print("Operation cancelled")
            return False
    else:
        # Add Group_Keywords column with empty values
        df['Group_Keywords'] = ''
        print("✓ Added Group_Keywords column (empty for all ASINs)")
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
    print("-" * 70)
    print(df.head(10))
    print("-" * 70)
    print()

    # Confirm save
    response = input("Save changes to account_managers.xlsx? (y/n): ").strip().lower()

    if response == 'y':
        try:
            df.to_excel(file_path, index=False)
            print(f"\n✓ Successfully updated {file_path}")
            print()
            print("=" * 70)
            print("NEXT STEPS")
            print("=" * 70)
            print()
            print("1. Open account_managers.xlsx in Excel")
            print()
            print("2. Fill Group_Keywords column with 2-3 words to identify WhatsApp groups:")
            print("   Example:")
            print("   ASIN        | Brand | Group_Keywords")
            print("   ------------|-------|------------------")
            print("   B0FDKYHTYM  | Zlade | Zlade VIP")
            print("   B018LLT596  | Zlade | Zlade Team A")
            print("   B0153FDCCY  | Sony  | Sony Alerts")
            print()
            print("3. Leave Group_Keywords EMPTY to send to Phone_Number instead")
            print()
            print("4. Messages will be grouped by Brand + Group_Keywords:")
            print("   - All 'Zlade VIP' ASINs → One message to 'Zlade VIP' group")
            print("   - All 'Zlade Team A' ASINs → One message to 'Zlade Team A' group")
            print("   - Each message uses Brand in template for context")
            print()
            print("5. If group search fails, system automatically falls back to Phone_Number")
            print()
            print("6. Test with: python main.py --mode test-group --group \"Your Group Keywords\"")
            print()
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
    Add Group_Keywords Column Helper
    =================================

    This script adds a Group_Keywords column to your account_managers.xlsx file.

    HOW IT WORKS:
    -------------
    • Group_Keywords: 2-3 words to search for WhatsApp group
    • System searches WhatsApp for groups matching these keywords
    • Messages are grouped by: Brand + Group_Keywords
    • Brand column is REQUIRED (used in message template)

    EXAMPLE EXCEL FILE:
    ------------------
    ASIN        | Brand | Phone       | Group_Keywords
    ------------|-------|-------------|------------------
    B0FDKYHTYM  | Zlade | +9198765... | Zlade VIP        ← Search for "Zlade VIP" group
    B018LLT596  | Zlade | +9198765... | Zlade VIP        ← Same group (combined message)
    B0153FDCCY  | Zlade | +9198776... | Zlade Team A     ← Different group
    B0BY9CKX94  | Sony  | +9198787... | Sony Alerts      ← Sony group
    B0DM9BCNG1  | LG    | +9198798... |                  ← Empty = use phone number

    RESULTING MESSAGES:
    -------------------
    1. One message to "Zlade VIP" group with 2 ASINs (brand: Zlade)
    2. One message to "Zlade Team A" group with 1 ASIN (brand: Zlade)
    3. One message to "Sony Alerts" group with 1 ASIN (brand: Sony)
    4. One message to +9198798... phone number with 1 ASIN (brand: LG)

    WHY THIS DESIGN:
    ----------------
    ✓ One brand can have multiple groups (Zlade VIP, Zlade Team A, etc.)
    ✓ Brand name appears in message template regardless of target
    ✓ Keywords make groups easy to identify (no need for exact names)
    ✓ Automatic fallback to phone if group not found
    ✓ All configuration in one Excel file
    """)

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        show_usage()
        return

    success = add_group_keywords_column()

    if success:
        print("\n✓ Operation completed successfully!")
    else:
        print("\n✗ Operation failed or cancelled")

if __name__ == "__main__":
    main()
