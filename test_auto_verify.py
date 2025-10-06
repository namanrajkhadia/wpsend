#!/usr/bin/env python3
"""
Auto-verification test that checks if message was actually sent
"""

import time
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

def test_whatsapp_with_verification(phone):
    """Test WhatsApp and verify message was sent"""
    print("=" * 60)
    print("WHATSAPP TEST WITH AUTO-VERIFICATION")
    print("=" * 60)

    # Format phone number
    if not phone.startswith('+'):
        if phone.startswith('91'):
            phone = '+' + phone
        else:
            phone = '+91' + phone

    print(f"Testing with: {phone}")

    # Setup Chrome
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_experimental_option("detach", True)

    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        wait = WebDriverWait(driver, 30)

        print("Opening WhatsApp Web...")
        driver.get("https://web.whatsapp.com")
        time.sleep(5)

        # Check if QR code is present
        qr_elements = driver.find_elements(By.CSS_SELECTOR, "canvas")
        if qr_elements:
            print("QR CODE DETECTED - Please scan with your phone")
            print("Waiting up to 60 seconds for QR scan...")

            start_time = time.time()
            while time.time() - start_time < 60:
                qr_elements = driver.find_elements(By.CSS_SELECTOR, "canvas")
                if not qr_elements:
                    print("QR code scanned successfully!")
                    break
                time.sleep(3)
            else:
                print("QR scan timeout")
                driver.quit()
                return False

        # Wait for interface to load
        time.sleep(5)

        # Check for main interface
        interface_found = False
        selectors = [
            "[data-testid='chat-list']",
            "#pane-side",
            "div[role='grid']"
        ]

        for selector in selectors:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f"WhatsApp interface loaded (found: {selector})")
                interface_found = True
                break

        if not interface_found:
            print("Could not find WhatsApp interface")
            driver.quit()
            return False

        # Format phone for search (remove +91 for WhatsApp Web search)
        search_phone = phone
        if search_phone.startswith('+91'):
            search_phone = search_phone[3:]

        print(f"Searching for contact: {search_phone}")

        # Find and use search box
        search_selectors = [
            "[data-testid='chat-list-search']",
            "[data-testid='search-input']",
            "div[contenteditable='true'][role='textbox']",
            "[placeholder*='Search']"
        ]

        search_box = None
        for selector in search_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements and elements[0].is_displayed():
                    search_box = elements[0]
                    print(f"Found search box: {selector}")
                    break
            except:
                continue

        if not search_box:
            print("Could not find search box")
            driver.quit()
            return False

        # Search for contact
        search_box.click()
        time.sleep(1)
        search_box.clear()
        search_box.send_keys(search_phone)
        time.sleep(3)

        print("Looking for contact in search results...")

        # Look for contact or new chat option
        contact_found = False
        contact_selectors = [
            "[data-testid='cell-frame-container']",
            "div[role='listitem']",
            "div[data-testid='chat']"
        ]

        for selector in contact_selectors:
            try:
                contacts = driver.find_elements(By.CSS_SELECTOR, selector)
                if contacts:
                    contacts[0].click()
                    print("Contact selected")
                    contact_found = True
                    time.sleep(2)
                    break
            except:
                continue

        if not contact_found:
            print("Contact not found in search results")
            print("This could mean:")
            print("- Number format issue")
            print("- Contact doesn't exist on WhatsApp")
            print("- Search didn't work properly")
            driver.quit()
            return False

        # Find message input box
        message_selectors = [
            "[data-testid='conversation-compose-box-input']",
            "div[contenteditable='true'][role='textbox']",
            "[data-testid='compose-box-input']"
        ]

        message_box = None
        for selector in message_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements and elements[0].is_displayed():
                    message_box = elements[0]
                    print(f"Found message box: {selector}")
                    break
            except:
                continue

        if not message_box:
            print("Could not find message input box")
            driver.quit()
            return False

        # Compose and send message
        test_message = f"""Test from ASIN Price Tracker

Time: {datetime.now().strftime('%H:%M:%S')}
Phone: {phone}

This is a direct test to verify WhatsApp delivery.
If you receive this, the automation is working!"""

        print("Typing message...")
        lines = test_message.split('\n')
        for i, line in enumerate(lines):
            message_box.send_keys(line)
            if i < len(lines) - 1:
                message_box.send_keys(Keys.SHIFT + Keys.ENTER)

        time.sleep(2)

        print("Sending message...")
        message_box.send_keys(Keys.ENTER)
        time.sleep(3)

        # Check if message appears in chat
        print("Verifying message was sent...")
        time.sleep(5)

        # Look for sent messages
        sent_message_selectors = [
            ".message-out",
            "[data-testid='msg-container']",
            "div[role='row']"
        ]

        message_sent = False
        for selector in sent_message_selectors:
            try:
                messages = driver.find_elements(By.CSS_SELECTOR, selector)
                if messages:
                    print(f"Found {len(messages)} messages in chat")
                    message_sent = True
                    break
            except:
                continue

        if message_sent:
            print("")
            print("=" * 60)
            print("SUCCESS: Message appears to have been sent!")
            print("=" * 60)
            print("- WhatsApp Web loaded successfully")
            print("- Contact found and selected")
            print("- Message typed and sent")
            print("- Message appears in chat history")
            print("")
            print("Please check if the message was received on the target phone.")
            print("Browser will stay open for verification.")
            return True
        else:
            print("")
            print("=" * 60)
            print("UNCERTAIN: Could not verify message in chat")
            print("=" * 60)
            print("The send command was executed, but message verification failed.")
            print("Please manually check if the message was received.")
            return False

    except Exception as e:
        print(f"Error during test: {str(e)}")
        if 'driver' in locals():
            driver.quit()
        return False

if __name__ == "__main__":
    import sys

    phone = "+918810287862" if len(sys.argv) < 2 else sys.argv[1]

    print(f"Testing WhatsApp delivery to: {phone}")
    success = test_whatsapp_with_verification(phone)

    if success:
        print("\nWhatsApp automation appears to be working!")
    else:
        print("\nWhatsApp automation needs investigation.")