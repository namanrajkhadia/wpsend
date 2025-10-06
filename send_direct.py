#!/usr/bin/env python3
"""
Send message directly using the current WhatsApp Web session
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
import time
from datetime import datetime

def send_to_current_session(phone_number, message):
    """Connect to existing WhatsApp Web session and send message"""

    print("=" * 60)
    print("DIRECT WHATSAPP SEND")
    print("=" * 60)
    print(f"Sending to: {phone_number}")
    print(f"Message: {message[:50]}...")
    print()

    try:
        # Connect to existing Chrome session
        chrome_options = Options()
        chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

        # Try to connect to existing session
        try:
            driver = webdriver.Chrome(options=chrome_options)
            print("✓ Connected to existing Chrome session!")
        except:
            print("Could not connect to existing session.")
            print("Please make sure WhatsApp Web is open in Chrome.")
            print("If not, run: python setup_fresh.py")
            return False

        wait = WebDriverWait(driver, 10)

        # Navigate to WhatsApp Web if not already there
        current_url = driver.current_url
        if 'web.whatsapp.com' not in current_url:
            print("Navigating to WhatsApp Web...")
            driver.get("https://web.whatsapp.com")
            time.sleep(5)

        # Format phone for search
        search_phone = phone_number
        if search_phone.startswith('+91'):
            search_phone = search_phone[3:]

        print(f"Searching for contact: {search_phone}")

        # Find search box
        search_selectors = [
            "[data-testid='chat-list-search']",
            "[placeholder*='Search']",
            "div[contenteditable='true'][role='textbox']"
        ]

        search_box = None
        for selector in search_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements and elements[0].is_displayed():
                    search_box = elements[0]
                    print(f"✓ Found search box")
                    break
            except:
                continue

        if not search_box:
            print("✗ Could not find search box")
            return False

        # Search for contact
        search_box.click()
        time.sleep(1)
        search_box.clear()
        search_box.send_keys(search_phone)
        time.sleep(3)

        # Click on first result
        try:
            contact = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='cell-frame-container']"))
            )
            contact.click()
            print("✓ Contact selected")
            time.sleep(2)
        except:
            print("✗ Contact not found")
            return False

        # Find message box
        message_selectors = [
            "[data-testid='conversation-compose-box-input']",
            "div[contenteditable='true'][role='textbox']"
        ]

        message_box = None
        for selector in message_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements and elements[0].is_displayed():
                    message_box = elements[0]
                    print("✓ Found message box")
                    break
            except:
                continue

        if not message_box:
            print("✗ Could not find message box")
            return False

        # Send message
        print("Typing and sending message...")

        lines = message.split('\n')
        for i, line in enumerate(lines):
            message_box.send_keys(line)
            if i < len(lines) - 1:
                message_box.send_keys(Keys.SHIFT + Keys.ENTER)

        time.sleep(1)
        message_box.send_keys(Keys.ENTER)
        time.sleep(3)

        print("✓ Message sent!")
        print()
        print("Please check your WhatsApp to verify the message was delivered.")
        print("The browser tab will remain open for verification.")

        return True

    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def main():
    phone = "+918810287862"

    test_message = f"""Test from ASIN Price Tracker

Sent at: {datetime.now().strftime('%H:%M:%S on %Y-%m-%d')}
Phone: {phone}

This message confirms WhatsApp automation is working!
Session persistence successful - no QR scan needed.

✓ Automation ready for production use."""

    print("Testing WhatsApp message delivery...")
    success = send_to_current_session(phone, test_message)

    if success:
        print("\n🎉 SUCCESS! WhatsApp automation is working!")
        print("\nYour system is now ready for:")
        print("• Automatic ASIN price alerts")
        print("• Bulk message sending to account managers")
        print("• No more QR code scanning required")
        print("\nUse: python main.py --mode once")
    else:
        print("\n❌ Message sending failed")
        print("Make sure WhatsApp Web is open and logged in")

if __name__ == "__main__":
    main()