import time
import logging
import os
import json
from datetime import datetime, timedelta
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from config import MESSAGE_TEMPLATE, BRAND_MESSAGE_TEMPLATE, WHATSAPP_DELAY

class WhatsAppSelenium:
    def __init__(self):
        self.setup_logging()
        self.sent_messages_log = 'logs/sent_messages.csv'
        self.session_data_file = 'logs/whatsapp_session.json'
        self.driver = None
        self.wait = None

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

    def init_driver(self):
        """Initialize Chrome driver with WhatsApp Web"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-popup-blocking")
            chrome_options.add_argument("--profile-directory=Default")
            chrome_options.add_argument("--user-data-dir=C:/temp/chrome_whatsapp_profile")
            chrome_options.add_experimental_option("detach", True)

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.wait = WebDriverWait(self.driver, 20)

            self.logger.info("Chrome driver initialized successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize Chrome driver: {str(e)}")
            return False

    def open_whatsapp_web(self):
        """Open WhatsApp Web and handle QR code if needed"""
        try:
            self.logger.info("Opening WhatsApp Web...")
            self.driver.get("https://web.whatsapp.com")

            # Check if already logged in or need to scan QR
            try:
                # Wait for either QR code or chat interface
                self.wait.until(
                    lambda driver: driver.find_elements(By.CSS_SELECTOR, "canvas") or
                                 driver.find_elements(By.CSS_SELECTOR, "[data-testid='chat-list']")
                )

                # Check if QR code is present
                qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "canvas")
                if qr_elements:
                    self.logger.info("QR Code detected. Please scan with your phone...")
                    self.logger.info("Waiting for QR code scan (max 60 seconds)...")

                    # Wait for QR code to disappear (successful login)
                    start_time = time.time()
                    while time.time() - start_time < 60:
                        qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "canvas")
                        if not qr_elements:
                            break
                        time.sleep(2)

                    if qr_elements:
                        self.logger.error("QR code scan timeout. Please try again.")
                        return False

                # Wait for chat interface to load
                self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='chat-list']")))
                self.logger.info("WhatsApp Web loaded successfully!")

                # Save session info
                self.save_session_data()
                return True

            except Exception as e:
                self.logger.error(f"Error waiting for WhatsApp Web to load: {str(e)}")
                return False

        except Exception as e:
            self.logger.error(f"Error opening WhatsApp Web: {str(e)}")
            return False

    def save_session_data(self):
        """Save session data for future use"""
        try:
            session_data = {
                'timestamp': datetime.now().isoformat(),
                'status': 'logged_in'
            }
            with open(self.session_data_file, 'w') as f:
                json.dump(session_data, f)
            self.logger.info("Session data saved")
        except Exception as e:
            self.logger.error(f"Error saving session data: {str(e)}")

    def format_phone_number(self, phone):
        """Format phone number for WhatsApp (remove country code for search)"""
        phone_str = str(phone).strip()

        # Remove any non-digit characters except +
        import re
        phone_str = re.sub(r'[^\d+]', '', phone_str)

        # Remove country code for WhatsApp Web search
        if phone_str.startswith('+91'):
            phone_str = phone_str[3:]
        elif phone_str.startswith('91') and len(phone_str) > 10:
            phone_str = phone_str[2:]

        return phone_str

    def send_message(self, phone, message):
        """Send message to specific contact"""
        try:
            formatted_phone = self.format_phone_number(phone)
            self.logger.info(f"Sending message to {formatted_phone}")

            # Click on search box
            search_box = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='chat-list-search']"))
            )
            search_box.click()
            time.sleep(1)

            # Clear search and type phone number
            search_box.clear()
            search_box.send_keys(formatted_phone)
            time.sleep(2)

            # Click on the first search result
            try:
                contact = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='cell-frame-container']"))
                )
                contact.click()
                time.sleep(2)
            except:
                self.logger.error(f"Contact {formatted_phone} not found")
                return False

            # Find message input box and send message
            message_box = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']"))
            )

            # Split message into lines and send
            lines = message.split('\n')
            for i, line in enumerate(lines):
                message_box.send_keys(line)
                if i < len(lines) - 1:  # Don't add shift+enter after last line
                    message_box.send_keys(Keys.SHIFT + Keys.ENTER)

            time.sleep(1)

            # Send the message
            message_box.send_keys(Keys.ENTER)
            time.sleep(2)

            self.logger.info(f"Message sent successfully to {formatted_phone}")
            return True

        except Exception as e:
            self.logger.error(f"Error sending message to {phone}: {str(e)}")
            return False

    def close_driver(self):
        """Close the driver"""
        try:
            if self.driver:
                self.driver.quit()
                self.logger.info("Driver closed successfully")
        except Exception as e:
            self.logger.error(f"Error closing driver: {str(e)}")

    # Methods from original WhatsAppSender class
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
        return False  # Disabled as requested

    def send_whatsapp_message(self, phone, message):
        """Main method to send WhatsApp message"""
        try:
            # Initialize driver if not already done
            if not self.driver:
                if not self.init_driver():
                    return False
                if not self.open_whatsapp_web():
                    return False

            # Send the message
            return self.send_message(phone, message)

        except Exception as e:
            self.logger.error(f"Error in send_whatsapp_message: {str(e)}")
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

        try:
            # Initialize driver once for all messages
            if not self.init_driver():
                self.logger.error("Failed to initialize driver")
                return
            if not self.open_whatsapp_web():
                self.logger.error("Failed to open WhatsApp Web")
                return

            # Group by Brand and Phone_Number to send one message per brand per manager
            grouped = data_df.groupby(['Brand', 'Phone_Number', 'Account_Manager'])

            for (brand, phone, manager), group in grouped:
                try:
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
                    if self.send_message(phone, message):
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

        except Exception as e:
            self.logger.error(f"Error in send_messages_to_managers: {str(e)}")
        finally:
            # Keep browser open for future use
            # self.close_driver()
            pass

        total_asins = len(data_df)
        self.logger.info(f"Message sending complete. Brand groups sent: {success_count}, Total ASINs processed: {total_asins}, Skipped: {skip_count}, Errors: {error_count}")

    def send_test_message(self, phone, test_message="Test message from ASIN Price Tracker"):
        """Send a test message to verify WhatsApp functionality"""
        self.logger.info("Sending test message...")
        return self.send_whatsapp_message(phone, test_message)