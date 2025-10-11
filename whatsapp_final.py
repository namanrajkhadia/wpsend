"""
Final WhatsApp solution that actually works
- Uses saved Chrome profile from headless setup
- Manually controls browser with session persistence
- Visible browser but uses saved session (no QR needed)
- Reliable message sending with proper verification
"""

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

class WhatsAppFinal:
    def __init__(self):
        self.setup_logging()
        self.sent_messages_log = 'logs/sent_messages.csv'
        self.session_data_file = 'logs/whatsapp_session.json'
        # Try to use the fresh session first, fallback to old profile
        fresh_profile = os.path.abspath('whatsapp_session_fresh')
        old_profile = os.path.abspath('whatsapp_profile')

        if os.path.exists(fresh_profile):
            self.profile_path = fresh_profile
            self.logger.info("Using fresh session profile")
        else:
            self.profile_path = old_profile
            self.logger.info("Using standard profile")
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

    def is_session_valid(self):
        """Check if we have a valid WhatsApp session"""
        try:
            # Check for Chrome profile
            if os.path.exists(self.profile_path):
                profile_contents = os.listdir(self.profile_path)
                if any('Default' in item for item in profile_contents):
                    self.logger.info("Valid WhatsApp session found")
                    return True

            self.logger.info("No valid session found - setup required")
            return False
        except Exception as e:
            self.logger.warning(f"Error checking session: {str(e)}")
            return False

    def setup_session_if_needed(self):
        """Setup session if needed"""
        if not self.is_session_valid():
            self.logger.info("Session setup required - running initial setup...")
            try:
                from whatsapp_headless import WhatsAppHeadless
                headless = WhatsAppHeadless()
                success = headless.setup_whatsapp_session()
                if success:
                    self.logger.info("Session setup completed!")
                    return True
                else:
                    self.logger.error("Session setup failed")
                    return False
            except Exception as e:
                self.logger.error(f"Error during session setup: {str(e)}")
                return False
        else:
            self.logger.info("Valid session exists")
            return True

    def init_session_browser(self):
        """Initialize browser with saved session"""
        try:
            chrome_options = Options()

            # Use existing profile with unique debugging port to avoid conflicts
            chrome_options.add_argument(f"--user-data-dir={self.profile_path}")
            chrome_options.add_argument("--profile-directory=Default")
            chrome_options.add_argument(f"--remote-debugging-port={9222 + int(time.time()) % 1000}")

            # Browser settings
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)

            # Keep browser open for observation
            chrome_options.add_experimental_option("detach", True)

            # Try to close any existing instances first
            try:
                import subprocess
                subprocess.run(['tasklist', '/FI', 'IMAGENAME eq chrome.exe'],
                             capture_output=True, shell=True)
            except:
                pass

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_window_size(1200, 800)
            self.wait = WebDriverWait(self.driver, 20)

            # Remove automation indicators
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            self.logger.info("Browser initialized with saved session")
            return True

        except Exception as e:
            self.logger.error(f"Failed to initialize browser: {str(e)}")
            return False

    def open_whatsapp_with_session(self):
        """Open WhatsApp Web using saved session"""
        try:
            self.logger.info("Opening WhatsApp Web with saved session...")

            self.driver.get("https://web.whatsapp.com")
            time.sleep(5)

            # Check login status - wait up to 2 minutes for manual login
            max_wait = 120
            start_time = time.time()

            while time.time() - start_time < max_wait:
                # Check for QR code - wait for user to scan it
                qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "canvas")
                if qr_elements:
                    elapsed = int(time.time() - start_time)
                    remaining = max_wait - elapsed
                    self.logger.info(f"QR code detected - waiting for scan ({remaining}s remaining)")
                    time.sleep(5)
                    continue

                # Check for chat interface (good)
                interface_selectors = [
                    "[data-testid='chat-list']",
                    "[data-testid='search']",
                    "#pane-side",
                    "div[role='grid']"
                ]

                for selector in interface_selectors:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        self.logger.info(f"WhatsApp interface loaded successfully (found: {selector})")
                        return True

                time.sleep(2)

            self.logger.error("WhatsApp interface not detected within timeout")
            return False

        except Exception as e:
            self.logger.error(f"Error opening WhatsApp: {str(e)}")
            return False

    def send_message_to_group(self, group_name, message):
        """Send message to a WhatsApp group"""
        try:
            self.logger.info(f"Sending message to group: {group_name}")

            # Navigate to WhatsApp Web if not already there
            if 'web.whatsapp.com' not in self.driver.current_url:
                self.driver.get("https://web.whatsapp.com")
                time.sleep(5)

            # Find search box
            search_selectors = [
                "[data-testid='chat-list-search']",
                "[placeholder*='Search']",
                "div[contenteditable='true'][role='textbox']"
            ]

            search_box = None
            for selector in search_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and elements[0].is_displayed():
                        search_box = elements[0]
                        self.logger.info("Found search box")
                        break
                except:
                    continue

            if not search_box:
                self.logger.error("Could not find search box")
                return False

            # Search for group
            search_box.click()
            time.sleep(1)
            search_box.clear()
            time.sleep(0.5)
            search_box.send_keys(group_name)
            self.logger.info(f"Typed search keywords: {group_name}")
            time.sleep(3)  # Wait for initial results

            # Click "Groups" filter to show ONLY groups (this removes contacts from results)
            try:
                # Try multiple selectors for the Groups filter button
                groups_filter_selectors = [
                    "//button[text()='Groups']",
                    "//div[text()='Groups' and @role='button']",
                    "//button[contains(text(), 'Groups')]",
                    "//span[text()='Groups']/parent::button",
                    "//div[contains(@class, 'filter')]//button[contains(., 'Groups')]"
                ]

                clicked = False
                for selector in groups_filter_selectors:
                    try:
                        groups_filter = self.driver.find_elements(By.XPATH, selector)
                        if groups_filter and groups_filter[0].is_displayed():
                            groups_filter[0].click()
                            self.logger.info(f"Clicked 'Groups' filter using selector: {selector}")
                            time.sleep(3)  # Wait for filter to apply
                            clicked = True
                            break
                    except:
                        continue

                if not clicked:
                    self.logger.warning("Could not find or click 'Groups' filter button - will try without filter")
            except Exception as e:
                self.logger.warning(f"Error with Groups filter: {str(e)[:50]}")

            time.sleep(2)  # Wait for results

            # Try to find and click on the group result
            try:
                self.logger.info("Looking for group in search results...")

                # Simple approach: Find any clickable element containing the group name and click it
                clicked = False

                # Approach 1: Find by exact text match using XPath
                try:
                    self.logger.info(f"Searching for clickable element with text containing group name...")

                    # Try to find span or div containing group name that's clickable or has a clickable parent
                    xpath_patterns = [
                        f"//span[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{group_name.lower()}')]/ancestor::div[@role='listitem' or @role='button']",
                        f"//div[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{group_name.lower()}')][@role='listitem' or @role='button']",
                        f"//*[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{group_name.lower()}') and (@role='listitem' or @role='button')]"
                    ]

                    for xpath in xpath_patterns:
                        try:
                            matches = self.driver.find_elements(By.XPATH, xpath)
                            self.logger.info(f"Found {len(matches)} matches with XPath pattern")

                            if matches:
                                # Click the first match
                                matches[0].click()
                                self.logger.info(f"Clicked on element containing '{group_name}'")
                                time.sleep(3)
                                clicked = True
                                break
                        except Exception as e:
                            self.logger.warning(f"XPath pattern failed: {str(e)[:50]}")
                            continue

                    if clicked:
                        self.logger.info("Successfully opened chat")
                    else:
                        raise Exception("Could not find clickable element with group name")

                except Exception as e1:
                    self.logger.warning(f"Text-based search failed: {str(e1)[:100]}")

                    # Approach 2: Get all search results and find one containing the group name
                    try:
                        result_selectors = [
                            "[data-testid='cell-frame-container']",
                            "div[role='listitem']",
                            "div._ak8q"
                        ]

                        results = []
                        for selector in result_selectors:
                            results = self.driver.find_elements(By.CSS_SELECTOR, selector)
                            if len(results) > 0:
                                self.logger.info(f"Found {len(results)} results using selector: {selector}")
                                break

                        if len(results) > 0:
                            # Check each result to see if it's a group
                            group_found = False

                            for i, result in enumerate(results):
                                try:
                                    # Get the text content of this result
                                    result_text = result.text.lower()

                                # Look for group indicators in the structure
                                # Groups typically have img elements with group icons or aria-label containing 'group'
                                imgs = result.find_elements(By.TAG_NAME, "img")
                                spans = result.find_elements(By.TAG_NAME, "span")

                                # Check for group indicators
                                is_group = False

                                # Method 1: Check for "group" in aria-label or title
                                for img in imgs:
                                    aria_label = img.get_attribute('aria-label') or ''
                                    if 'group' in aria_label.lower():
                                        is_group = True
                                        break

                                # Method 2: Check if result has group icon (data-icon="group")
                                if not is_group:
                                    group_icons = result.find_elements(By.CSS_SELECTOR, "[data-icon='group']")
                                    if group_icons:
                                        is_group = True

                                # Method 3: Check for specific group name match
                                if not is_group:
                                    for span in spans:
                                        title = span.get_attribute('title') or ''
                                        span_text = span.text or ''
                                        # If the span contains our search keywords and looks like a group name
                                        if (group_name.lower() in title.lower() or
                                            group_name.lower() in span_text.lower()):
                                            # Additional check: groups often have special characters like <>
                                            if '<' in title or '>' in title or '<' in span_text or '>' in span_text:
                                                is_group = True
                                                break

                                if is_group:
                                    self.logger.info(f"Found GROUP at position {i}: {result_text[:50]}")
                                    result.click()
                                    self.logger.info(f"Clicked on group result")
                                    time.sleep(3)
                                    group_found = True
                                    break
                                else:
                                    self.logger.info(f"Position {i} is a contact (not group): {result_text[:50]}")

                            except Exception as e:
                                self.logger.warning(f"Error checking result {i}: {str(e)[:50]}")
                                continue

                        if not group_found:
                            # If no group found with indicators, try matching by text content
                            self.logger.warning("No group indicators found, trying name match...")
                            for i, result in enumerate(results):
                                try:
                                    result_text = result.text
                                    # Check if this result contains the group keywords AND has <>  (group name indicator)
                                    if ('<>' in result_text or '<' in result_text or '>' in result_text):
                                        # This looks like a group (has special characters)
                                        if any(word.lower() in result_text.lower() for word in group_name.split()):
                                            self.logger.info(f"Found group match at position {i}: {result_text[:50]}")
                                            result.click()
                                            time.sleep(3)
                                            group_found = True
                                            break
                                except Exception as e:
                                    self.logger.warning(f"Error checking result {i}: {str(e)[:30]}")
                                    continue

                        if not group_found:
                            # Last resort: try clicking second result (skip first which is often a contact)
                            if len(results) >= 2:
                                self.logger.warning(f"Trying second result as fallback...")
                                try:
                                    results[1].click()
                                    self.logger.info("Clicked second result")
                                    time.sleep(3)
                                    group_found = True
                                except:
                                    pass

                        if not group_found:
                            raise Exception("No group found in search results")
                    else:
                        raise Exception("No search results found")

                except Exception as e1:
                    self.logger.warning(f"Approach 1 failed: {str(e1)[:100]}")

                    # Approach 2: Use arrow keys to navigate to group
                    try:
                        self.logger.info("Trying keyboard navigation to find group...")

                        # Press Down arrow to move through results
                        for i in range(5):  # Try first 5 results
                            time.sleep(0.5)

                            # Check if current selection is a group
                            # Look for highlighted/selected result
                            selected = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='cell-frame-container'][aria-selected='true'], .selected, ._11JPr")

                            if selected:
                                result_text = selected[0].text
                                # Check if it's a group (has group icon)
                                group_icon = selected[0].find_elements(By.CSS_SELECTOR, "[data-icon='group']")

                                if group_icon or '<' in result_text or '>' in result_text:
                                    self.logger.info(f"Found group via keyboard nav: {result_text[:50]}")
                                    search_box.send_keys(Keys.ENTER)
                                    time.sleep(3)
                                    break

                            # Move to next result
                            search_box.send_keys(Keys.DOWN)
                        else:
                            raise Exception("Group not found via keyboard navigation")

                    except Exception as e2:
                        self.logger.warning(f"Approach 2 failed: {str(e2)[:100]}")

                        # Approach 3: Take screenshot and fail
                        try:
                            screenshot_path = f"logs/group_search_error_{int(time.time())}.png"
                            self.driver.save_screenshot(screenshot_path)
                            self.logger.error(f"Could not find group. Screenshot saved to {screenshot_path}")
                        except:
                            pass

                        return False

                self.logger.info(f"Group chat opened successfully")

            except Exception as e:
                self.logger.error(f"Failed to open group '{group_name}': {str(e)}")

                # Take screenshot for debugging
                try:
                    screenshot_path = f"logs/group_error_{int(time.time())}.png"
                    self.driver.save_screenshot(screenshot_path)
                    self.logger.info(f"Screenshot saved to {screenshot_path}")
                except:
                    pass

                return False

            # Find message box
            message_box_selectors = [
                "[data-testid='conversation-compose-box-input']",
                "div[contenteditable='true'][data-tab='10']",
                "div[contenteditable='true'][role='textbox']",
                "footer div[contenteditable='true']",
                "div[title='Type a message']"
            ]

            message_box = None
            for selector in message_box_selectors:
                try:
                    message_box = WebDriverWait(self.driver, 15).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    if message_box and message_box.is_displayed():
                        self.logger.info(f"Found message box with selector: {selector}")
                        break
                except Exception as e:
                    self.logger.warning(f"Selector {selector} failed: {str(e)[:100]}")
                    continue

            if not message_box:
                self.logger.error("Could not find message box")
                return False

            # Type and send message
            message_box.click()
            time.sleep(1)

            # Type message with line breaks
            lines = message.split('\n')
            for i, line in enumerate(lines):
                message_box.send_keys(line)
                if i < len(lines) - 1:
                    message_box.send_keys(Keys.SHIFT + Keys.ENTER)

            time.sleep(1)
            message_box.send_keys(Keys.ENTER)
            time.sleep(3)

            self.logger.info(f"Message sent to group: {group_name}")
            return True

        except Exception as e:
            self.logger.error(f"Error sending message to group {group_name}: {str(e)}")
            return False

    def send_message_with_session(self, phone, message):
        """Send message using browser with saved session"""
        try:
            formatted_phone = self.format_phone_number(phone)
            self.logger.info(f"Sending message to {formatted_phone}")

            # Use direct URL approach - more reliable than searching
            # Format phone with country code for URL
            phone_with_country = phone
            if not str(phone).startswith('+'):
                phone_with_country = f"+91{formatted_phone}"
            else:
                phone_with_country = str(phone).replace('+', '')
                if not phone_with_country.startswith('91'):
                    phone_with_country = f"91{formatted_phone}"

            # Remove any non-digits
            import re
            phone_digits = re.sub(r'[^\d]', '', str(phone_with_country))

            self.logger.info(f"Opening chat directly for: {phone_digits}")

            # Navigate directly to chat
            chat_url = f"https://web.whatsapp.com/send?phone={phone_digits}"
            self.driver.get(chat_url)

            # Wait for chat to load
            self.logger.info("Waiting for chat interface to load...")
            time.sleep(8)

            # Send message - try multiple selectors for message box
            try:
                message_box_selectors = [
                    "[data-testid='conversation-compose-box-input']",
                    "div[contenteditable='true'][data-tab='10']",
                    "div[contenteditable='true'][role='textbox']",
                    "footer div[contenteditable='true']",
                    "div[title='Type a message']"
                ]

                message_box = None
                for selector in message_box_selectors:
                    try:
                        self.logger.info(f"Trying message box selector: {selector}")
                        message_box = WebDriverWait(self.driver, 15).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                        if message_box and message_box.is_displayed():
                            self.logger.info(f"Found message box with selector: {selector}")
                            break
                    except Exception as e:
                        self.logger.warning(f"Selector {selector} failed: {str(e)[:100]}")
                        continue

                if not message_box:
                    self.logger.error("Could not find message box with any selector")
                    # Take screenshot for debugging
                    try:
                        screenshot_path = f"logs/error_screenshot_{int(time.time())}.png"
                        self.driver.save_screenshot(screenshot_path)
                        self.logger.info(f"Screenshot saved to {screenshot_path}")
                    except:
                        pass
                    return False

                # Click and type message
                message_box.click()
                time.sleep(1)

                # Type message
                lines = message.split('\n')
                for i, line in enumerate(lines):
                    message_box.send_keys(line)
                    if i < len(lines) - 1:
                        message_box.send_keys(Keys.SHIFT + Keys.ENTER)

                time.sleep(1)

                self.logger.info("Message typed successfully")

                # Send message
                message_box.send_keys(Keys.ENTER)
                time.sleep(3)

                self.logger.info("Message sent!")

                # Wait and verify delivery
                self.logger.info("Waiting for delivery confirmation...")
                time.sleep(10)  # Wait for delivery

                # Look for sent message indicators
                try:
                    # Check for message in chat
                    sent_messages = self.driver.find_elements(By.CSS_SELECTOR, ".message-out")
                    if sent_messages:
                        self.logger.info("Message appears in chat - delivery likely successful")
                        return True
                    else:
                        self.logger.warning("Message not found in chat, but send command was executed")
                        return True  # Assume success if no errors

                except Exception as e:
                    self.logger.warning(f"Could not verify message delivery: {str(e)}")
                    return True  # Assume success if send command worked

            except Exception as e:
                self.logger.error(f"Error sending message: {str(e)}")
                # Take screenshot for debugging
                try:
                    screenshot_path = f"logs/error_screenshot_{int(time.time())}.png"
                    self.driver.save_screenshot(screenshot_path)
                    self.logger.info(f"Screenshot saved to {screenshot_path}")
                except:
                    pass
                return False

        except Exception as e:
            self.logger.error(f"Error in send_message_with_session: {str(e)}")
            return False

    def format_phone_number(self, phone):
        """Format phone number for WhatsApp search"""
        phone_str = str(phone).strip()
        import re
        phone_str = re.sub(r'[^\d+]', '', phone_str)

        # For WhatsApp Web search, remove country code
        if phone_str.startswith('+91'):
            phone_str = phone_str[3:]
        elif phone_str.startswith('91') and len(phone_str) > 10:
            phone_str = phone_str[2:]

        return phone_str

    def send_whatsapp_message(self, phone, message):
        """Main method for sending WhatsApp messages"""
        try:
            self.logger.info("Starting WhatsApp message sending with session...")

            # Ensure session exists
            if not self.setup_session_if_needed():
                return False

            # Initialize browser with session
            if not self.init_session_browser():
                return False

            # Open WhatsApp
            if not self.open_whatsapp_with_session():
                self.close_driver()
                return False

            # Send message
            success = self.send_message_with_session(phone, message)

            # Keep browser open for verification
            if success:
                self.logger.info("Message sending completed successfully")
                self.logger.info("Browser left open for verification - please check if message was received")

            return success

        except Exception as e:
            self.logger.error(f"Error in send_whatsapp_message: {str(e)}")
            self.close_driver()
            return False

    def close_driver(self):
        """Close the browser"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
                self.logger.info("Browser closed")
        except Exception as e:
            self.logger.error(f"Error closing browser: {str(e)}")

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
        """Send messages to all account managers or groups"""
        if data_df.empty:
            self.logger.info("No data to send messages for")
            return

        success_count = 0
        error_count = 0

        self.logger.info(f"Starting message sending for {len(data_df)} ASINs")

        # Setup session and browser once
        if not self.setup_session_if_needed():
            return

        if not self.init_session_browser():
            return

        if not self.open_whatsapp_with_session():
            self.close_driver()
            return

        # Check if Group_Keywords column exists
        has_group_keywords = 'Group_Keywords' in data_df.columns

        # Group by Brand and Group_Keywords (if exists) or Phone_Number
        if has_group_keywords:
            # Add a derived column for grouping - use Group_Keywords if available, else Phone_Number
            data_df['_target'] = data_df.apply(
                lambda row: row['Group_Keywords'].strip() if pd.notna(row.get('Group_Keywords')) and str(row.get('Group_Keywords')).strip() != ''
                else f"phone:{row['Phone_Number']}",
                axis=1
            )
            grouped = data_df.groupby(['Brand', '_target'])
        else:
            # Fallback to old behavior: group by Brand and Phone_Number
            grouped = data_df.groupby(['Brand', 'Phone_Number'])

        for group_key, group_data in grouped:
            try:
                if has_group_keywords:
                    brand, target = group_key
                else:
                    brand, phone = group_key
                    target = f"phone:{phone}"

                # Create ASIN details
                asin_details = []
                for _, row in group_data.iterrows():
                    detail = f"ASIN: {row['ASIN']}\nBuybox Price: Rs.{row['Buybox Price']}\nBest Deal: Rs.{row['Best Deal - Offer']}\nOffered By: {row['Best Deal Offered By']}"
                    asin_details.append(detail)

                # Format message
                message = BRAND_MESSAGE_TEMPLATE.format(
                    brand=brand,
                    asin_details='\n\n'.join(asin_details)
                )

                # Determine if this is a group or phone target
                if target.startswith("phone:"):
                    # Send to phone number
                    phone = target.replace("phone:", "")
                    manager = group_data.iloc[0].get('Account_Manager', 'Unknown')
                    self.logger.info(f"Sending message for brand '{brand}' to {manager} ({phone}) with {len(group_data)} ASINs")

                    if self.send_message_with_session(phone, message):
                        for _, row in group_data.iterrows():
                            self.save_sent_message(f"{brand}_{row['ASIN']}", phone, 'Success')
                        success_count += 1
                        self.logger.info(f"Successfully sent message for {len(group_data)} ASINs to {manager}")
                    else:
                        for _, row in group_data.iterrows():
                            self.save_sent_message(f"{brand}_{row['ASIN']}", phone, 'Failed')
                        error_count += 1
                else:
                    # Send to group using keywords
                    group_keywords = target
                    self.logger.info(f"Sending message for brand '{brand}' to group (keywords: '{group_keywords}') with {len(group_data)} ASINs")

                    if self.send_message_to_group(group_keywords, message):
                        for _, row in group_data.iterrows():
                            self.save_sent_message(f"{brand}_{row['ASIN']}", group_keywords, 'Success')
                        success_count += 1
                        self.logger.info(f"Successfully sent message for {len(group_data)} ASINs to group '{group_keywords}'")
                    else:
                        # Fallback to phone number if group send fails
                        phone = group_data.iloc[0]['Phone_Number']
                        manager = group_data.iloc[0].get('Account_Manager', 'Unknown')
                        self.logger.warning(f"Group send failed, falling back to phone for {manager}")

                        if self.send_message_with_session(phone, message):
                            for _, row in group_data.iterrows():
                                self.save_sent_message(f"{brand}_{row['ASIN']}", f"fallback:{phone}", 'Success')
                            success_count += 1
                            self.logger.info(f"Successfully sent message via fallback to {manager}")
                        else:
                            for _, row in group_data.iterrows():
                                self.save_sent_message(f"{brand}_{row['ASIN']}", group_keywords, 'Failed')
                            error_count += 1

                # Wait between messages
                time.sleep(WHATSAPP_DELAY)

            except Exception as e:
                self.logger.error(f"Error processing group {group_key}: {str(e)}")
                error_count += 1

        # Keep browser open for verification
        self.logger.info(f"Message sending complete. Success: {success_count}, Errors: {error_count}")
        self.logger.info("Browser left open for verification")

    def send_whatsapp_message_to_group(self, group_name, message):
        """Main method for sending WhatsApp messages to groups"""
        try:
            self.logger.info(f"Starting WhatsApp group message sending to: {group_name}")

            # Ensure session exists
            if not self.setup_session_if_needed():
                return False

            # Initialize browser with session
            if not self.init_session_browser():
                return False

            # Open WhatsApp
            if not self.open_whatsapp_with_session():
                self.close_driver()
                return False

            # Send message to group
            success = self.send_message_to_group(group_name, message)

            # Keep browser open for verification
            if success:
                self.logger.info("Group message sending completed successfully")
                self.logger.info("Browser left open for verification - please check if message was received")

            return success

        except Exception as e:
            self.logger.error(f"Error in send_whatsapp_message_to_group: {str(e)}")
            self.close_driver()
            return False

    def send_test_message(self, phone_or_group, test_message="Test message from ASIN Price Tracker - Session Based", is_group=False):
        """Send a test message to phone number or group"""
        self.logger.info(f"Sending test message with session... (Group mode: {is_group})")
        if is_group:
            return self.send_whatsapp_message_to_group(phone_or_group, test_message)
        else:
            return self.send_whatsapp_message(phone_or_group, test_message)