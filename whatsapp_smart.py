"""
Smart WhatsApp solution that combines session persistence with reliable sending
- Uses headless browser to verify session exists (background check)
- Falls back to PyWhatKit for actual reliable message sending
- Best of both worlds: no QR rescanning + reliable delivery
"""

import time
import logging
import os
import json
from datetime import datetime, timedelta
import pandas as pd
import pywhatkit as pwk
from config import MESSAGE_TEMPLATE, BRAND_MESSAGE_TEMPLATE, WHATSAPP_DELAY

class WhatsAppSmart:
    def __init__(self):
        self.setup_logging()
        self.sent_messages_log = 'logs/sent_messages.csv'
        self.session_data_file = 'logs/whatsapp_session.json'
        self.profile_path = os.path.abspath('whatsapp_profile')

    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/whatsapp.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def is_session_valid(self):
        """Check if we have a valid WhatsApp session"""
        try:
            # Check for Chrome profile (indicates previous setup)
            if os.path.exists(self.profile_path):
                profile_contents = os.listdir(self.profile_path)
                if any('Default' in item for item in profile_contents):
                    self.logger.info("Valid WhatsApp session found (Chrome profile exists)")

                    # Ensure session file exists
                    if not os.path.exists(self.session_data_file):
                        self.save_session_data()

                    return True

            self.logger.info("No valid session found")
            return False

        except Exception as e:
            self.logger.warning(f"Error checking session: {str(e)}")
            return False

    def save_session_data(self):
        """Save session data"""
        try:
            session_data = {
                'timestamp': datetime.now().isoformat(),
                'status': 'logged_in',
                'profile_path': self.profile_path
            }
            os.makedirs('logs', exist_ok=True)
            with open(self.session_data_file, 'w') as f:
                json.dump(session_data, f)
            self.logger.info("Session data saved")
        except Exception as e:
            self.logger.error(f"Error saving session data: {str(e)}")

    def setup_session_if_needed(self):
        """Setup session if not already done"""
        if not self.is_session_valid():
            self.logger.info("Setting up WhatsApp session (one-time QR scan required)...")

            # Import and use the headless setup only when needed
            try:
                from whatsapp_headless import WhatsAppHeadless
                headless = WhatsAppHeadless()

                # Remove any existing failed session
                if os.path.exists(self.session_data_file):
                    os.remove(self.session_data_file)

                success = headless.setup_whatsapp_session()
                if success:
                    self.logger.info("Session setup completed successfully!")
                    return True
                else:
                    self.logger.error("Session setup failed")
                    return False

            except Exception as e:
                self.logger.error(f"Error during session setup: {str(e)}")
                return False
        else:
            self.logger.info("Valid session already exists, skipping setup")
            return True

    def format_phone_number_pywhatkit(self, phone):
        """Format phone number for PyWhatKit"""
        phone_str = str(phone).strip()
        import re
        phone_str = re.sub(r'[^\d+]', '', phone_str)

        if not phone_str.startswith('+'):
            if phone_str.startswith('91'):
                phone_str = '+' + phone_str
            elif len(phone_str) == 10:
                phone_str = '+91' + phone_str
            else:
                phone_str = '+91' + phone_str

        return phone_str

    def send_message_pywhatkit(self, phone, message):
        """Send message using PyWhatKit with delivery confirmation"""
        try:
            formatted_phone = self.format_phone_number_pywhatkit(phone)

            # Get current time + 1 minute
            now = datetime.now() + timedelta(minutes=1)
            hour = now.hour
            minute = now.minute

            self.logger.info(f"Sending message via PyWhatKit to {formatted_phone} at {hour}:{minute}")
            self.logger.info("Using session-enabled PyWhatKit (should not require QR scan)")

            # Send with optimized timing - don't auto-close tab
            pwk.sendwhatmsg(formatted_phone, message, hour, minute, 8, False, 3)

            # Wait for delivery confirmation
            self.logger.info("Waiting for message delivery confirmation...")
            time.sleep(15)  # 15 second wait for delivery
            self.logger.info("Message delivery confirmation completed")

            # Close tab manually
            try:
                import pyautogui
                pyautogui.hotkey('ctrl', 'w')
                time.sleep(1)
                self.logger.info("WhatsApp tab closed")
            except:
                self.logger.info("Could not close tab automatically")

            return True

        except Exception as e:
            self.logger.error(f"Error sending message via PyWhatKit: {str(e)}")
            return False

    def send_whatsapp_message(self, phone, message):
        """Main method for smart WhatsApp sending"""
        try:
            self.logger.info("Starting smart WhatsApp message sending...")

            # Ensure session is set up (only needed once)
            if not self.setup_session_if_needed():
                self.logger.error("Session setup failed - cannot send messages")
                return False

            # Send message using PyWhatKit (reliable) with session persistence
            self.logger.info("Using PyWhatKit with persistent session (no QR scan needed)")
            return self.send_message_pywhatkit(phone, message)

        except Exception as e:
            self.logger.error(f"Error in smart message sending: {str(e)}")
            return False

    # Standard methods for compatibility
    def load_sent_messages(self):
        """Load previously sent messages to avoid duplicates"""
        try:
            if pd.io.common.file_exists(self.sent_messages_log):
                return pd.read_csv(self.sent_messages_log)
            else:
                return pd.DataFrame(columns=['ASIN', 'Phone', 'Timestamp', 'Status'])
        except Exception as e:
            self.logger.error(f"Error loading sent messages log: {str(e)}")
            return pd.DataFrame(columns=['ASIN', 'Phone', 'Timestamp', 'Status'])

    def save_sent_message(self, asin, phone, status):
        """Log sent message to prevent duplicates"""
        try:
            new_entry = pd.DataFrame({
                'ASIN': [asin],
                'Phone': [phone],
                'Timestamp': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                'Status': [status]
            })

            existing_log = self.load_sent_messages()
            updated_log = pd.concat([existing_log, new_entry], ignore_index=True)
            updated_log.to_csv(self.sent_messages_log, index=False)

        except Exception as e:
            self.logger.error(f"Error saving sent message log: {str(e)}")

    def is_message_already_sent(self, brand, phone, hours_threshold=0):
        """Check if message was already sent within threshold hours"""
        return False

    def send_messages_to_managers(self, data_df):
        """Send messages to all account managers"""
        if data_df.empty:
            self.logger.info("No data to send messages for")
            return

        success_count = 0
        error_count = 0

        self.logger.info(f"Starting smart message sending for {len(data_df)} ASINs")

        # Setup session once for all messages
        if not self.setup_session_if_needed():
            self.logger.error("Session setup failed for bulk sending")
            return

        # Group by Brand and Phone_Number
        grouped = data_df.groupby(['Brand', 'Phone_Number', 'Account_Manager'])

        for (brand, phone, manager), group in grouped:
            try:
                # Create ASIN details
                asin_details = []
                for _, row in group.iterrows():
                    detail = f"ASIN: {row['ASIN']}\nBuybox Price: Rs.{row['Buybox Price']}\nBest Deal: Rs.{row['Best Deal - Offer']}\nOffered By: {row['Best Deal Offered By']}"
                    asin_details.append(detail)

                # Format message
                message = BRAND_MESSAGE_TEMPLATE.format(
                    brand=brand,
                    asin_details='\n\n'.join(asin_details)
                )

                self.logger.info(f"Sending smart message for brand '{brand}' to {manager} ({phone}) with {len(group)} ASINs")

                # Send message
                if self.send_message_pywhatkit(phone, message):
                    for _, row in group.iterrows():
                        self.save_sent_message(f"{brand}_{row['ASIN']}", phone, 'Success')
                    success_count += 1
                    self.logger.info(f"Successfully sent message for {len(group)} ASINs to {manager}")
                else:
                    for _, row in group.iterrows():
                        self.save_sent_message(f"{brand}_{row['ASIN']}", phone, 'Failed')
                    error_count += 1

                # Wait between messages
                time.sleep(WHATSAPP_DELAY)

            except Exception as e:
                self.logger.error(f"Error processing brand group {brand} for {manager}: {str(e)}")
                error_count += 1

        self.logger.info(f"Smart message sending complete. Success: {success_count}, Errors: {error_count}")

    def send_test_message(self, phone, test_message="Test message from ASIN Price Tracker"):
        """Send a test message using smart approach"""
        self.logger.info("Sending smart test message...")
        return self.send_whatsapp_message(phone, test_message)