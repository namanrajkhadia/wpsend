#!/usr/bin/env python3
"""
Fresh setup that creates a new session for WhatsApp
"""

import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait

def fresh_whatsapp_setup():
    """Create a fresh WhatsApp Web session"""
    print("=" * 60)
    print("FRESH WHATSAPP SETUP")
    print("=" * 60)
    print()
    print("This will:")
    print("1. Open a new Chrome browser")
    print("2. Go to WhatsApp Web")
    print("3. Show QR code for you to scan")
    print("4. Save the session for future use")
    print()
    print("After this, all automation will work without QR scanning!")
    print()

    try:
        # Create fresh profile path
        profile_path = os.path.abspath('whatsapp_session_fresh')

        # Remove old profile if exists
        if os.path.exists(profile_path):
            import shutil
            try:
                shutil.rmtree(profile_path)
                print("Removed old session")
            except:
                print("Could not remove old session, proceeding...")

        print("Setting up fresh Chrome profile...")

        chrome_options = Options()

        # Use fresh profile
        chrome_options.add_argument(f"--user-data-dir={profile_path}")
        chrome_options.add_argument("--profile-directory=Default")

        # Browser settings
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_experimental_option("detach", True)

        # Keep browser open
        chrome_options.add_experimental_option("detach", True)

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_window_size(1200, 800)

        print("Opening WhatsApp Web...")
        driver.get("https://web.whatsapp.com")
        time.sleep(5)

        # Check for QR code
        qr_elements = driver.find_elements(By.CSS_SELECTOR, "canvas")
        if qr_elements:
            print("")
            print("=" * 60)
            print("QR CODE IS READY!")
            print("=" * 60)
            print()
            print("📱 Open WhatsApp on your phone")
            print("⚙️  Go to Settings > Linked Devices")
            print("📷 Tap 'Link a Device'")
            print("🔍 Scan the QR code on your screen")
            print()
            print("Waiting for QR scan (up to 2 minutes)...")

            # Wait for QR scan
            start_time = time.time()
            while time.time() - start_time < 120:
                qr_elements = driver.find_elements(By.CSS_SELECTOR, "canvas")
                if not qr_elements:
                    print("✅ QR CODE SCANNED SUCCESSFULLY!")
                    break
                time.sleep(3)
                elapsed = int(time.time() - start_time)
                print(f"   Waiting... ({elapsed}s elapsed)")
            else:
                print("❌ QR scan timeout - please try again")
                driver.quit()
                return False

        # Wait for interface to load
        print("Waiting for WhatsApp interface to load...")
        time.sleep(10)

        # Check if loaded successfully
        interface_selectors = [
            "[data-testid='chat-list']",
            "#pane-side",
            "div[role='grid']"
        ]

        interface_loaded = False
        for selector in interface_selectors:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f"✅ WhatsApp interface loaded! (found: {selector})")
                interface_loaded = True
                break

        if interface_loaded:
            # Save session data
            import json
            session_data = {
                'timestamp': time.time(),
                'status': 'logged_in',
                'profile_path': profile_path
            }

            os.makedirs('logs', exist_ok=True)
            with open('logs/whatsapp_session.json', 'w') as f:
                json.dump(session_data, f)

            # Update main profile path
            main_profile = os.path.abspath('whatsapp_profile')
            if os.path.exists(main_profile):
                try:
                    import shutil
                    shutil.rmtree(main_profile)
                except:
                    pass

            try:
                import shutil
                shutil.copytree(profile_path, main_profile)
                print("✅ Session saved to main profile")
            except:
                print("⚠️  Could not copy to main profile, but session is working")

            print("")
            print("=" * 60)
            print("🎉 SETUP COMPLETE!")
            print("=" * 60)
            print()
            print("Your WhatsApp session has been saved successfully!")
            print("From now on, all automation will work without QR scanning.")
            print()
            print("The browser will stay open for you to verify everything looks good.")
            print("You can close it when ready.")
            print()
            print("Test your automation now with:")
            print("  python test_auto_verify.py +918810287862")

            return True
        else:
            print("❌ WhatsApp interface did not load properly")
            driver.quit()
            return False

    except Exception as e:
        print(f"❌ Error during setup: {str(e)}")
        return False

if __name__ == "__main__":
    success = fresh_whatsapp_setup()

    if success:
        print("\n🚀 Ready to use WhatsApp automation!")
    else:
        print("\n🔧 Setup failed - please try again")