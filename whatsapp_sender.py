import pywhatkit as pwk
import time
import logging
from datetime import datetime, timedelta
import pandas as pd
from config import MESSAGE_TEMPLATE, BRAND_MESSAGE_TEMPLATE, WHATSAPP_DELAY

class WhatsAppSender:
    def __init__(self):
        self.setup_logging()
        self.sent_messages_log = 'logs/sent_messages.csv'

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

    def load_sent_messages(self):
        """Load previously sent messages to avoid duplicates"""
        try:
            if pd.io.common.file_exists(self.sent_messages_log):
                return pd.read_csv(self.sent_messages_log)
            else:
                # Create empty DataFrame with required columns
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

            # Load existing log
            existing_log = self.load_sent_messages()

            # Append new entry
            updated_log = pd.concat([existing_log, new_entry], ignore_index=True)

            # Save back to CSV
            updated_log.to_csv(self.sent_messages_log, index=False)

        except Exception as e:
            self.logger.error(f"Error saving sent message log: {str(e)}")

    def is_message_already_sent(self, brand, phone, hours_threshold=0):
        """Check if message was already sent within threshold hours (disabled by default)"""
        # 24-hour limit removed as requested - always return False to allow sending
        return False

    def format_phone_number(self, phone):
        """Format phone number for WhatsApp (add country code if needed)"""
        phone_str = str(phone).strip()

        # Remove any non-digit characters except +
        import re
        phone_str = re.sub(r'[^\d+]', '', phone_str)

        # If doesn't start with +, assume it's an Indian number
        if not phone_str.startswith('+'):
            if phone_str.startswith('91'):
                phone_str = '+' + phone_str
            elif len(phone_str) == 10:
                phone_str = '+91' + phone_str
            else:
                phone_str = '+91' + phone_str

        return phone_str

    def send_whatsapp_message(self, phone, message):
        """Send WhatsApp message using pywhatkit with optimized timing"""
        try:
            formatted_phone = self.format_phone_number(phone)

            # Get current time + 1 minute (reduced from 2 minutes for faster execution)
            now = datetime.now() + timedelta(minutes=1)
            hour = now.hour
            minute = now.minute

            self.logger.info(f"Sending WhatsApp to {formatted_phone} at {hour}:{minute}")
            self.logger.info("Timing: Open in <10s, Wait 20s for load, Send in <10s")

            # Send message with optimized timing:
            # - wait_time: 8 seconds (open WhatsApp in <10 seconds)
            # - tab_close: True (automatically close tab after sending)
            # - close_time: 8 seconds (send message in <10 seconds after WhatsApp loads)
            # Note: PyWhatKit has built-in 20-second wait after opening WhatsApp
            pwk.sendwhatmsg(formatted_phone, message, hour, minute, 8, True, 8)

            self.logger.info(f"Message sent successfully to {formatted_phone}")
            return True

        except Exception as e:
            self.logger.error(f"Error sending WhatsApp message to {phone}: {str(e)}")
            return False

    def send_messages_to_managers(self, data_df):
        """Send messages to all account managers for their ASINs, grouped by brand"""
        if data_df.empty:
            self.logger.info("No data to send messages for")
            return

        success_count = 0
        skip_count = 0
        error_count = 0

        self.logger.info(f"Starting to send messages for {len(data_df)} ASINs")

        # Group by Brand and Phone_Number to send one message per brand per manager
        grouped = data_df.groupby(['Brand', 'Phone_Number', 'Account_Manager'])

        for (brand, phone, manager), group in grouped:
            try:
                # Check if message already sent for this brand and phone (24-hour limit removed)
                if self.is_message_already_sent(brand, phone):
                    skip_count += len(group)
                    continue

                # Create ASIN details for all ASINs in this brand
                asin_details = []
                for _, row in group.iterrows():
                    detail = f"ASIN: {row['ASIN']}\nBuybox Price: Rs.{row['Buybox Price']}\nBest Deal: Rs.{row['Best Deal - Offer']}\nOffered By: {row['Best Deal Offered By']}"
                    asin_details.append(detail)

                # Format the grouped message
                message = BRAND_MESSAGE_TEMPLATE.format(
                    brand=brand,
                    asin_details='\n\n'.join(asin_details)
                )

                self.logger.info(f"Sending grouped message for brand '{brand}' to {manager} ({phone}) with {len(group)} ASINs")

                # Send message
                if self.send_whatsapp_message(phone, message):
                    # Log each ASIN as sent successfully
                    for _, row in group.iterrows():
                        self.save_sent_message(f"{brand}_{row['ASIN']}", phone, 'Success')
                    success_count += 1
                    self.logger.info(f"Successfully sent grouped message for {len(group)} ASINs to {manager}")
                else:
                    # Log each ASIN as failed
                    for _, row in group.iterrows():
                        self.save_sent_message(f"{brand}_{row['ASIN']}", phone, 'Failed')
                    error_count += 1

                # Wait between messages to avoid spam detection
                time.sleep(WHATSAPP_DELAY)

            except Exception as e:
                self.logger.error(f"Error processing brand group {brand} for {manager}: {str(e)}")
                error_count += 1

        total_asins = len(data_df)
        self.logger.info(f"Message sending complete. Brand groups sent: {success_count}, Total ASINs processed: {total_asins}, Skipped: {skip_count}, Errors: {error_count}")

    def send_test_message(self, phone, test_message="Test message from ASIN Price Tracker"):
        """Send a test message to verify WhatsApp functionality"""
        self.logger.info("Sending test message...")
        return self.send_whatsapp_message(phone, test_message)