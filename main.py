#!/usr/bin/env python3
"""
ASIN Price Tracker - Main Application
Monitors Incentive files and sends WhatsApp alerts to account managers
"""

import sys
import os
import time
from datetime import datetime
import argparse

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from excel_processor import ExcelProcessor
from whatsapp_hybrid import WhatsAppHybrid
from whatsapp_headless import WhatsAppHeadless
from whatsapp_smart import WhatsAppSmart
from whatsapp_final import WhatsAppFinal
from config import DOWNLOADS_PATH, ACCOUNT_MANAGER_FILE, USE_SELENIUM_WHATSAPP, USE_HEADLESS_WHATSAPP, USE_SMART_WHATSAPP, USE_FINAL_WHATSAPP

class ASINPriceTracker:
    def __init__(self):
        self.processor = ExcelProcessor(DOWNLOADS_PATH, ACCOUNT_MANAGER_FILE)
        # Choose WhatsApp method based on configuration
        if USE_FINAL_WHATSAPP:
            self.whatsapp_sender = WhatsAppFinal()
            print("Using final WhatsApp (session browser + manual control)")
        elif USE_SMART_WHATSAPP:
            self.whatsapp_sender = WhatsAppSmart()
            print("Using smart WhatsApp (session persistence + reliable sending)")
        elif USE_HEADLESS_WHATSAPP:
            self.whatsapp_sender = WhatsAppHeadless()
            print("Using headless WhatsApp (background mode)")
        else:
            self.whatsapp_sender = WhatsAppHybrid(use_selenium=USE_SELENIUM_WHATSAPP)
            print("Using visible WhatsApp mode")
        print("ASIN Price Tracker initialized")

    def run_once(self):
        """Run the tracker once - check for files and send messages"""
        print("\n" + "="*50)
        print(f"Starting scan at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*50)

        try:
            # Process the complete workflow
            result_data = self.processor.process_complete_workflow()

            if result_data is None or result_data.empty:
                print("No ASINs found that need attention")
                return

            print(f"Found {len(result_data)} ASINs requiring account manager attention")

            # Display the data
            print("\nASINs to be notified:")
            for _, row in result_data.iterrows():
                print(f"  • ASIN: {row['ASIN']} | Manager: {row.get('Account_Manager', 'N/A')} | Buybox: Rs.{row['Buybox Price']} | Best Deal: Rs.{row['Best Deal - Offer']}")

            # Ask user confirmation before sending messages
            response = input(f"\nSend WhatsApp messages to {len(result_data)} account managers? (y/n): ").strip().lower()

            if response == 'y':
                print("Sending WhatsApp messages...")
                self.whatsapp_sender.send_messages_to_managers(result_data)
                print("Message sending process completed")
            else:
                print("Message sending skipped by user")

        except Exception as e:
            print(f"Error during execution: {str(e)}")
            import traceback
            traceback.print_exc()

    def test_whatsapp(self, phone_number):
        """Test WhatsApp functionality"""
        print(f"Testing WhatsApp functionality with {phone_number}")
        success = self.whatsapp_sender.send_test_message(phone_number)
        if success:
            print("Test message sent successfully")
        else:
            print("Failed to send test message")

    def test_whatsapp_group(self, group_name):
        """Test WhatsApp group messaging functionality"""
        print(f"Testing WhatsApp group functionality with group: {group_name}")
        test_message = f"Test message from ASIN Price Tracker - Group Test\nSent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        success = self.whatsapp_sender.send_test_message(group_name, test_message, is_group=True)
        if success:
            print("Test message sent successfully to group")
        else:
            print("Failed to send test message to group")

    def monitor_continuous(self):
        """Continuously monitor for new files"""
        print("Starting continuous monitoring mode...")
        print("Press Ctrl+C to stop")

        try:
            while True:
                self.run_once()
                print(f"Waiting 5 minutes for next check...")
                time.sleep(300)  # Wait 5 minutes

        except KeyboardInterrupt:
            print("\nMonitoring stopped by user")

def setup_account_manager_template():
    """Create a template Excel file for account managers"""
    import pandas as pd

    template_data = {
        'ASIN': ['B09ABC123', 'B09DEF456', 'B09GHI789', 'B09JKL012'],
        'Brand': ['Zlade', 'Zlade', 'Sony', 'Samsung'],
        'Account_Manager': ['John Doe', 'Jane Smith', 'Mike Johnson', 'Sarah Lee'],
        'Phone_Number': ['+919876543210', '+919876543210', '+919876543211', '+919876543212'],
        'Group_Keywords': ['Zlade VIP', 'Zlade Team A', 'Sony Alerts', '']  # 2-3 words to identify group
    }

    template_df = pd.DataFrame(template_data)
    template_df.to_excel('account_managers_template.xlsx', index=False)
    print("Created account_managers_template.xlsx - please fill with your data")
    print("\nTemplate includes:")
    print("  • ASIN: Product ASIN code")
    print("  • Brand: Product brand (REQUIRED - used in message template)")
    print("  • Account_Manager: Manager name (for reference)")
    print("  • Phone_Number: Manager's phone number (fallback if group not found)")
    print("  • Group_Keywords: 2-3 words to search/identify WhatsApp group")
    print("\nHow Group_Keywords works:")
    print("  - Leave empty: Send to Phone_Number")
    print("  - Fill with keywords: System searches WhatsApp for matching group")
    print("  - Example: 'Zlade VIP' will search for group containing these words")
    print("\nNote: Multiple ASINs with same Brand+Group_Keywords will be grouped in one message")

def main():
    parser = argparse.ArgumentParser(description='ASIN Price Tracker')
    parser.add_argument('--mode', choices=['once', 'monitor', 'test', 'test-group', 'setup'], default='once',
                        help='Run mode: once (default), monitor, test, test-group, or setup')
    parser.add_argument('--phone', type=str, help='Phone number for test mode')
    parser.add_argument('--group', type=str, help='Group name for test-group mode')

    args = parser.parse_args()

    if args.mode == 'setup':
        setup_account_manager_template()
        return

    # Initialize tracker
    tracker = ASINPriceTracker()

    if args.mode == 'test':
        if not args.phone:
            phone = input("Enter phone number for test (with country code): ")
        else:
            phone = args.phone
        tracker.test_whatsapp(phone)

    elif args.mode == 'test-group':
        if not args.group:
            group = input("Enter WhatsApp group name: ")
        else:
            group = args.group
        tracker.test_whatsapp_group(group)

    elif args.mode == 'monitor':
        tracker.monitor_continuous()

    else:  # once mode
        tracker.run_once()

if __name__ == "__main__":
    print("""
    ASIN Price Tracker
    ==================
    This tool monitors Incentive.xls files and sends WhatsApp alerts
    to account managers when Buybox Price > Best Deal Offer
    """)

    # Check if account manager file exists
    if not os.path.exists(ACCOUNT_MANAGER_FILE):
        print(f"WARNING: Account manager file not found: {ACCOUNT_MANAGER_FILE}")
        print("TIP: Run 'python main.py --mode setup' to create a template")
        print("   Then fill it with your account manager data")
        print()

    main()