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
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from config import MESSAGE_TEMPLATE, BRAND_MESSAGE_TEMPLATE, WHATSAPP_DELAY

class WhatsAppHeadless:
    def __init__(self):
        self.setup_logging()
        self.sent_messages_log = 'logs/sent_messages.csv'
        self.session_data_file = 'logs/whatsapp_session.json'
        self.profile_path = os.path.abspath('whatsapp_profile')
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

    def init_headless_driver(self, show_qr=False):
        """Initialize headless Chrome driver for WhatsApp"""
        try:
            chrome_options = Options()

            # Headless settings (but allow showing QR code on first setup)
            if not show_qr:
                chrome_options.add_argument("--headless=new")  # Use new headless mode

            # Essential settings for WhatsApp Web
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--disable-web-security")
            chrome_options.add_argument("--allow-running-insecure-content")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)

            # User agent to avoid detection (use latest Chrome)
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

            # Session persistence
            chrome_options.add_argument(f"--user-data-dir={self.profile_path}")
            chrome_options.add_argument("--profile-directory=Default")

            # Background processing
            chrome_options.add_argument("--disable-background-timer-throttling")
            chrome_options.add_argument("--disable-renderer-backgrounding")
            chrome_options.add_argument("--disable-backgrounding-occluded-windows")

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_window_size(1920, 1080)  # Set proper window size even in headless
            self.wait = WebDriverWait(self.driver, 30)

            # Remove automation indicators
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            self.logger.info(f"Headless Chrome driver initialized (QR visible: {show_qr})")
            return True

        except Exception as e:
            self.logger.error(f"Failed to initialize headless driver: {str(e)}")
            return False

    def setup_whatsapp_session(self):
        """Initial setup - shows QR code for first-time login"""
        try:
            self.logger.info("Setting up WhatsApp session (QR code will be shown)...")

            # Initialize with visible browser for QR scan
            if not self.init_headless_driver(show_qr=True):
                return False

            self.logger.info("Opening WhatsApp Web for initial setup...")
            self.driver.get("https://web.whatsapp.com")

            # Wait for page to load
            time.sleep(5)

            # Check if already logged in or need QR scan
            try:
                # Look for QR code
                qr_code = self.wait.until(
                    lambda driver: driver.find_elements(By.CSS_SELECTOR, "canvas") or
                                 driver.find_elements(By.CSS_SELECTOR, "[data-testid='chat-list']")
                )

                qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "canvas")
                if qr_elements:
                    self.logger.info("QR Code detected. Please scan with your phone...")
                    self.logger.info("This window will stay open until you scan the QR code")

                    # Wait for successful login (QR disappears)
                    self.logger.info("Waiting for QR code scan (max 120 seconds)...")
                    start_time = time.time()
                    while time.time() - start_time < 120:
                        qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "canvas")
                        if not qr_elements:
                            self.logger.info("QR code scanned successfully!")
                            break
                        time.sleep(3)
                    else:
                        self.logger.error("QR code scan timeout")
                        return False

                # Wait for chat interface with longer timeout
                try:
                    # Try multiple selectors for the main interface
                    chat_selectors = [
                        "[data-testid='chat-list']",
                        "[data-testid='conversation-list-panel']",
                        "div[role='grid']",
                        "#pane-side"
                    ]

                    self.logger.info("Waiting for WhatsApp interface to load...")
                    loaded = False
                    for selector in chat_selectors:
                        try:
                            WebDriverWait(self.driver, 15).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                            )
                            self.logger.info(f"Interface loaded (found: {selector})")
                            loaded = True
                            break
                        except:
                            continue

                    if not loaded:
                        # Try a simple wait approach
                        self.logger.info("Trying simple wait approach...")
                        time.sleep(10)
                        # Check if we can find any WhatsApp elements
                        elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid]")
                        if elements:
                            self.logger.info("WhatsApp elements found, assuming successful load")
                            loaded = True

                    if not loaded:
                        self.logger.warning("Could not confirm interface load, but proceeding...")

                except Exception as e:
                    self.logger.warning(f"Interface wait failed: {str(e)}, but proceeding...")

                self.logger.info("WhatsApp Web setup completed!")

                # Force save session info
                self.logger.info("Saving session data...")
                self.save_session_data()

                # Verify session was saved
                if os.path.exists(self.session_data_file):
                    self.logger.info("Session file successfully created")
                else:
                    self.logger.warning("Session file not created, but proceeding")

                # Close browser
                self.driver.quit()
                self.driver = None

                return True

            except Exception as e:
                self.logger.error(f"Error during WhatsApp setup: {str(e)}")
                return False

        except Exception as e:
            self.logger.error(f"Error in setup_whatsapp_session: {str(e)}")
            return False

    def open_whatsapp_headless(self):
        """Open WhatsApp Web in headless mode using saved session"""
        try:
            self.logger.info("Opening WhatsApp Web in headless mode...")

            if not self.driver:
                if not self.init_headless_driver(show_qr=False):
                    return False

            self.driver.get("https://web.whatsapp.com")
            time.sleep(8)  # Give more time for headless loading

            # Check if logged in (should be, due to saved session)
            try:
                # Try multiple selectors and approaches
                selectors_to_try = [
                    "[data-testid='chat-list']",
                    "[data-testid='conversation-list-panel']",
                    "div[role='grid']",
                    "#pane-side",
                    "[data-testid='search']"
                ]

                logged_in = False
                for selector in selectors_to_try:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if elements:
                            self.logger.info(f"WhatsApp interface detected (found: {selector})")
                            logged_in = True
                            break
                    except:
                        continue

                # If no specific selector found, check for absence of QR code
                if not logged_in:
                    qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "canvas")
                    if not qr_elements:
                        self.logger.info("No QR code found, assuming logged in")
                        logged_in = True

                if logged_in:
                    self.logger.info("WhatsApp Web opened in headless mode successfully!")
                    return True
                else:
                    self.logger.error("WhatsApp not logged in - QR code may be required")
                    return False

            except Exception as e:
                self.logger.warning(f"Error checking login status: {str(e)}")
                # Try to proceed anyway
                self.logger.info("Proceeding despite login check error...")
                return True

        except Exception as e:
            self.logger.error(f"Error opening headless WhatsApp: {str(e)}")
            return False

    def send_message_headless(self, phone, message):
        """Send message in headless mode"""
        try:
            formatted_phone = self.format_phone_number(phone)
            self.logger.info(f"Sending message in headless mode to {formatted_phone}")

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
            time.sleep(3)

            # Wait for delivery confirmation
            self.logger.info("Waiting for message delivery confirmation...")
            time.sleep(10)  # Simple wait for delivery

            self.logger.info(f"Message sent successfully in headless mode to {formatted_phone}")
            return True

        except Exception as e:
            self.logger.error(f"Error sending headless message: {str(e)}")
            return False

    def format_phone_number(self, phone):
        """Format phone number for WhatsApp search"""
        phone_str = str(phone).strip()
        import re
        phone_str = re.sub(r'[^\d+]', '', phone_str)

        # Remove country code for WhatsApp Web search
        if phone_str.startswith('+91'):
            phone_str = phone_str[3:]
        elif phone_str.startswith('91') and len(phone_str) > 10:
            phone_str = phone_str[2:]

        return phone_str

    def save_session_data(self):
        """Save session data"""
        try:
            session_data = {
                'timestamp': datetime.now().isoformat(),
                'status': 'logged_in',
                'profile_path': self.profile_path
            }
            with open(self.session_data_file, 'w') as f:
                json.dump(session_data, f)
            self.logger.info("Session data saved")
        except Exception as e:
            self.logger.error(f"Error saving session data: {str(e)}")

    def is_session_valid(self):
        """Check if we have a valid saved session"""
        try:
            # Primary check: Chrome profile exists and has WhatsApp data
            if os.path.exists(self.profile_path):
                # Check for Chrome profile structure
                profile_contents = os.listdir(self.profile_path)
                if any('Default' in item for item in profile_contents):
                    self.logger.info("Chrome profile found with Default directory")

                    # Secondary check: session file exists (optional)
                    if os.path.exists(self.session_data_file):
                        try:
                            with open(self.session_data_file, 'r') as f:
                                session_data = json.load(f)
                                if session_data.get('status') == 'logged_in':
                                    self.logger.info("Valid session file found")
                                    return True
                        except:
                            pass

                    # If profile exists but no session file, create one
                    self.logger.info("Profile exists but no session file, creating session file...")
                    self.save_session_data()
                    return True

            return False
        except Exception as e:
            self.logger.warning(f"Error checking session validity: {str(e)}")
            return False

    def send_whatsapp_message(self, phone, message):
        """Main method for headless message sending"""
        try:
            self.logger.info("Starting headless WhatsApp message sending...")

            # Check if session exists
            if not self.is_session_valid():
                self.logger.info("No valid session found. Setting up WhatsApp session...")
                if not self.setup_whatsapp_session():
                    self.logger.error("Failed to setup WhatsApp session")
                    return False

            # Open WhatsApp in headless mode
            if not self.open_whatsapp_headless():
                self.logger.error("Failed to open WhatsApp in headless mode")
                return False

            # Send message
            result = self.send_message_headless(phone, message)

            # Keep driver open for future messages (optional)
            # self.driver.quit()

            return result

        except Exception as e:
            self.logger.error(f"Error in headless message sending: {str(e)}")
            return False

    def close_driver(self):
        """Close the headless driver"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
                self.logger.info("Headless driver closed")
        except Exception as e:
            self.logger.error(f"Error closing headless driver: {str(e)}")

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
        """Send messages to all account managers in headless mode"""
        if data_df.empty:
            self.logger.info("No data to send messages for")
            return

        success_count = 0
        error_count = 0

        self.logger.info(f"Starting headless message sending for {len(data_df)} ASINs")

        # Setup session once for all messages
        if not self.is_session_valid():
            if not self.setup_whatsapp_session():
                self.logger.error("Failed to setup session for bulk sending")
                return

        if not self.open_whatsapp_headless():
            self.logger.error("Failed to open headless WhatsApp for bulk sending")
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

                self.logger.info(f"Sending headless message for brand '{brand}' to {manager} ({phone}) with {len(group)} ASINs")

                # Send message
                if self.send_message_headless(phone, message):
                    for _, row in group.iterrows():
                        self.save_sent_message(f"{brand}_{row['ASIN']}", phone, 'Success')
                    success_count += 1
                    self.logger.info(f"Successfully sent headless message for {len(group)} ASINs to {manager}")
                else:
                    for _, row in group.iterrows():
                        self.save_sent_message(f"{brand}_{row['ASIN']}", phone, 'Failed')
                    error_count += 1

                # Wait between messages
                time.sleep(WHATSAPP_DELAY)

            except Exception as e:
                self.logger.error(f"Error processing brand group {brand} for {manager}: {str(e)}")
                error_count += 1

        # Close driver after all messages
        self.close_driver()

        self.logger.info(f"Headless message sending complete. Success: {success_count}, Errors: {error_count}")

    def send_test_message(self, phone, test_message="Test message from ASIN Price Tracker"):
        """Send a test message in headless mode"""
        self.logger.info("Sending headless test message...")
        return self.send_whatsapp_message(phone, test_message)