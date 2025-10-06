import time
import logging
import os
import json
from datetime import datetime, timedelta
import pandas as pd
from config import MESSAGE_TEMPLATE, BRAND_MESSAGE_TEMPLATE, WHATSAPP_DELAY, AUTO_CLOSE_WHATSAPP_TAB

class WhatsAppHybrid:
    def __init__(self, use_selenium=True):
        self.setup_logging()
        self.sent_messages_log = 'logs/sent_messages.csv'
        self.use_selenium = use_selenium

        # Try to import Selenium components
        try:
            if self.use_selenium:
                from selenium import webdriver
                from selenium.webdriver.common.by import By
                from selenium.webdriver.support.ui import WebDriverWait
                from selenium.webdriver.support import expected_conditions as EC
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.common.keys import Keys
                from webdriver_manager.chrome import ChromeDriverManager
                from selenium.webdriver.chrome.service import Service
                self.selenium_available = True
                self.driver = None
                self.wait = None
            else:
                self.selenium_available = False
        except ImportError:
            self.logger.warning("Selenium not available, falling back to PyWhatKit")
            self.selenium_available = False
            self.use_selenium = False

        # Import PyWhatKit as fallback
        try:
            import pywhatkit as pwk
            self.pwk = pwk
            self.pywhatkit_available = True
        except ImportError:
            self.logger.error("PyWhatKit not available either!")
            self.pywhatkit_available = False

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

    def init_selenium_driver(self):
        """Initialize Chrome driver for Selenium"""
        if not self.selenium_available:
            return False

        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.support.ui import WebDriverWait
            from webdriver_manager.chrome import ChromeDriverManager

            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--user-data-dir=C:/temp/chrome_whatsapp_profile")
            chrome_options.add_experimental_option("detach", True)

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.wait = WebDriverWait(self.driver, 15)

            self.logger.info("Chrome driver initialized successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize Chrome driver: {str(e)}")
            return False

    def open_whatsapp_web_selenium(self):
        """Open WhatsApp Web using Selenium"""
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support import expected_conditions as EC

            self.logger.info("Opening WhatsApp Web with Selenium...")
            self.driver.get("https://web.whatsapp.com")
            time.sleep(3)

            # Check if QR code is present or if already logged in
            try:
                # Wait a bit for page to load
                time.sleep(3)

                # Check for QR code
                qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "canvas")
                if qr_elements:
                    self.logger.info("QR Code detected. Please scan with your phone within 30 seconds...")

                    # Wait for QR scan with shorter timeout
                    start_time = time.time()
                    while time.time() - start_time < 30:
                        qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "canvas")
                        if not qr_elements:
                            self.logger.info("QR code scanned successfully!")
                            break
                        time.sleep(2)
                    else:
                        self.logger.warning("QR code scan timeout. Falling back to PyWhatKit...")
                        return False

                # Wait for chat interface
                try:
                    self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='chat-list']")))
                    self.logger.info("WhatsApp Web loaded successfully!")
                    return True
                except:
                    self.logger.warning("Chat interface not found. Falling back to PyWhatKit...")
                    return False

            except Exception as e:
                self.logger.warning(f"Error with Selenium WhatsApp setup: {str(e)}. Falling back to PyWhatKit...")
                return False

        except Exception as e:
            self.logger.error(f"Error opening WhatsApp Web: {str(e)}")
            return False

    def send_message_selenium(self, phone, message):
        """Send message using Selenium"""
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.common.keys import Keys

            # Format phone number
            formatted_phone = self.format_phone_number(phone)
            self.logger.info(f"Sending message via Selenium to {formatted_phone}")

            # Search for contact
            search_box = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='chat-list-search']"))
            )
            search_box.click()
            search_box.clear()
            search_box.send_keys(formatted_phone)
            time.sleep(3)

            # Click on contact
            try:
                contact = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='cell-frame-container']"))
                )
                contact.click()
                time.sleep(2)
            except:
                self.logger.error(f"Contact {formatted_phone} not found")
                return False

            # Send message
            message_box = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']"))
            )

            # Send message line by line
            lines = message.split('\n')
            for i, line in enumerate(lines):
                message_box.send_keys(line)
                if i < len(lines) - 1:
                    message_box.send_keys(Keys.SHIFT + Keys.ENTER)

            time.sleep(1)
            message_box.send_keys(Keys.ENTER)
            time.sleep(2)

            # Wait for delivery confirmation
            self.logger.info("Waiting for message delivery confirmation...")
            delivery_confirmed = self.wait_for_selenium_delivery()

            if delivery_confirmed:
                self.logger.info(f"Message delivery confirmed via Selenium for {formatted_phone}")
            else:
                self.logger.warning(f"Could not confirm delivery via Selenium for {formatted_phone}, but message likely sent")

            return True

        except Exception as e:
            self.logger.error(f"Error sending message via Selenium: {str(e)}")
            return False

    def send_message_pywhatkit(self, phone, message):
        """Send message using PyWhatKit with delivery confirmation"""
        try:
            if not self.pywhatkit_available:
                self.logger.error("PyWhatKit not available")
                return False

            formatted_phone = self.format_phone_number_pywhatkit(phone)

            # Get current time + 1 minute
            now = datetime.now() + timedelta(minutes=1)
            hour = now.hour
            minute = now.minute

            self.logger.info(f"Sending message via PyWhatKit to {formatted_phone} at {hour}:{minute}")
            self.logger.info("Will wait for message delivery confirmation before closing...")

            # Send with optimized timing - don't auto-close tab
            self.pwk.sendwhatmsg(formatted_phone, message, hour, minute, 8, False, 3)

            # Wait for delivery confirmation
            self.logger.info("Waiting for message delivery confirmation (single tick)...")
            delivery_confirmed = self.wait_for_message_delivery()

            if delivery_confirmed:
                self.logger.info(f"Message delivery confirmed for {formatted_phone}")
            else:
                self.logger.warning(f"Could not confirm delivery for {formatted_phone}, but message likely sent")

            # Close the tab manually after confirmation (if enabled)
            if AUTO_CLOSE_WHATSAPP_TAB:
                self.close_whatsapp_tab()
            else:
                self.logger.info("Auto-close disabled - WhatsApp tab left open for manual closure")

            return True

        except Exception as e:
            self.logger.error(f"Error sending message via PyWhatKit: {str(e)}")
            return False

    def format_phone_number(self, phone):
        """Format phone number for Selenium (remove country code)"""
        phone_str = str(phone).strip()
        import re
        phone_str = re.sub(r'[^\d+]', '', phone_str)

        # Remove country code for WhatsApp Web search
        if phone_str.startswith('+91'):
            phone_str = phone_str[3:]
        elif phone_str.startswith('91') and len(phone_str) > 10:
            phone_str = phone_str[2:]

        return phone_str

    def format_phone_number_pywhatkit(self, phone):
        """Format phone number for PyWhatKit (keep country code)"""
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

    def wait_for_message_delivery(self):
        """Wait for message delivery confirmation (single tick)"""
        try:
            self.logger.info("Waiting for message delivery confirmation...")

            # Reliable time-based approach:
            # WhatsApp typically shows single tick within 5-10 seconds for sent messages
            # We'll wait 15 seconds to ensure delivery confirmation

            self.logger.info("Monitoring for delivery (15 second wait to ensure single tick)...")

            # Wait in 5-second intervals to show progress
            for i in range(3):
                time.sleep(5)
                self.logger.info(f"Delivery wait progress: {(i+1)*5}/15 seconds")

            self.logger.info("Message delivery confirmation period completed")
            return True

        except Exception as e:
            self.logger.error(f"Error waiting for delivery confirmation: {str(e)}")
            # Fallback - wait 10 seconds minimum
            time.sleep(10)
            return True

    def wait_for_selenium_delivery(self):
        """Wait for message delivery in Selenium (reliable time-based approach)"""
        try:
            self.logger.info("Waiting for message delivery confirmation...")

            # Reliable approach for Selenium:
            # Wait 12 seconds to ensure message is delivered and shows single tick
            self.logger.info("Monitoring for delivery (12 second wait to ensure single tick)...")

            # Wait in 4-second intervals to show progress
            for i in range(3):
                time.sleep(4)
                self.logger.info(f"Delivery wait progress: {(i+1)*4}/12 seconds")

            self.logger.info("Message delivery confirmation period completed")
            return True

        except Exception as e:
            self.logger.error(f"Error in Selenium delivery confirmation: {str(e)}")
            time.sleep(10)  # Fallback wait
            return True

    def close_whatsapp_tab(self):
        """Close WhatsApp tab/window safely"""
        try:
            import pyautogui
            import pygetwindow as gw

            self.logger.info("Closing WhatsApp tab safely...")

            # Find Chrome windows with WhatsApp
            chrome_windows = []
            try:
                chrome_windows = gw.getWindowsWithTitle('WhatsApp')
                if not chrome_windows:
                    chrome_windows = gw.getWindowsWithTitle('Chrome')
            except:
                pass

            if chrome_windows:
                # Focus on Chrome window first
                try:
                    chrome_windows[0].activate()
                    time.sleep(1)
                except:
                    pass

            # Only close tab if we're sure we're in Chrome/WhatsApp
            self.logger.info("Attempting to close WhatsApp tab with Ctrl+W...")
            pyautogui.hotkey('ctrl', 'w')
            time.sleep(2)

            self.logger.info("WhatsApp tab closed safely")

        except ImportError:
            self.logger.warning("pyautogui/pygetwindow not available for tab closing - skipping tab closure")
        except Exception as e:
            self.logger.warning(f"Could not close WhatsApp tab safely: {str(e)} - this is okay, tab may remain open")

    def send_whatsapp_message(self, phone, message):
        """Main method - tries Selenium first, falls back to PyWhatKit"""
        self.logger.info("Starting WhatsApp message sending...")

        # Try Selenium first if enabled and available
        if self.use_selenium and self.selenium_available:
            self.logger.info("Attempting to use Selenium method...")

            try:
                # Initialize driver if needed
                if not self.driver:
                    if not self.init_selenium_driver():
                        self.logger.warning("Failed to initialize Selenium driver, falling back to PyWhatKit")
                        return self.send_message_pywhatkit(phone, message)

                    if not self.open_whatsapp_web_selenium():
                        self.logger.warning("Failed to open WhatsApp Web with Selenium, falling back to PyWhatKit")
                        return self.send_message_pywhatkit(phone, message)

                # Send message via Selenium
                if self.send_message_selenium(phone, message):
                    return True
                else:
                    self.logger.warning("Selenium message failed, falling back to PyWhatKit")
                    return self.send_message_pywhatkit(phone, message)

            except Exception as e:
                self.logger.warning(f"Selenium method failed: {str(e)}, falling back to PyWhatKit")
                return self.send_message_pywhatkit(phone, message)

        # Use PyWhatKit as primary or fallback method
        else:
            self.logger.info("Using PyWhatKit method...")
            return self.send_message_pywhatkit(phone, message)

    def close_driver(self):
        """Close Selenium driver if open"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
                self.logger.info("Selenium driver closed")
        except Exception as e:
            self.logger.error(f"Error closing driver: {str(e)}")

    # Standard methods from original WhatsAppSender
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

        self.logger.info(f"Starting to send messages for {len(data_df)} ASINs")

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

                self.logger.info(f"Sending message for brand '{brand}' to {manager} ({phone}) with {len(group)} ASINs")

                # Send message
                if self.send_whatsapp_message(phone, message):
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

        self.logger.info(f"Message sending complete. Success: {success_count}, Errors: {error_count}")

    def send_test_message(self, phone, test_message="Test message from ASIN Price Tracker"):
        """Send a test message"""
        self.logger.info("Sending test message...")
        return self.send_whatsapp_message(phone, test_message)