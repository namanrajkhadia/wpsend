#!/usr/bin/env python3
"""Test script that automatically sends WhatsApp messages"""

import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from excel_processor import ExcelProcessor
from whatsapp_sender import WhatsAppSender
from config import DOWNLOADS_PATH, ACCOUNT_MANAGER_FILE

# Create processors
processor = ExcelProcessor(DOWNLOADS_PATH, ACCOUNT_MANAGER_FILE)
whatsapp_sender = WhatsAppSender()

print("ASIN Price Tracker - Auto Test Mode")
print("=" * 50)

# Process data
result_data = processor.process_complete_workflow()

if result_data is not None and not result_data.empty:
    print(f"Found {len(result_data)} ASINs requiring attention:")

    for _, row in result_data.iterrows():
        print(f"  • ASIN: {row['ASIN']} | Manager: {row.get('Account_Manager', 'N/A')} | Buybox: Rs.{row['Buybox Price']} | Best Deal: Rs.{row['Best Deal - Offer']}")

    print(f"\nSending WhatsApp messages automatically...")
    whatsapp_sender.send_messages_to_managers(result_data)
    print("Complete!")

else:
    print("No ASINs found that need attention")