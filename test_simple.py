#!/usr/bin/env python3
"""
Simple test script that bypasses the profile conflict issue
"""

import pywhatkit as pwk
from datetime import datetime, timedelta
import time

def simple_test(phone):
    """Simple test that works right now"""
    print("=" * 50)
    print("SIMPLE WHATSAPP TEST")
    print("=" * 50)

    # Format phone
    if not phone.startswith('+'):
        if phone.startswith('91'):
            phone = '+' + phone
        else:
            phone = '+91' + phone

    print(f"Testing with: {phone}")

    # Schedule for 1 minute from now
    now = datetime.now() + timedelta(minutes=1)
    hour = now.hour
    minute = now.minute

    print(f"Scheduled for: {hour:02d}:{minute:02d}")

    message = f"""Test from ASIN Tracker

Time: {datetime.now().strftime('%H:%M:%S')}
Date: {datetime.now().strftime('%Y-%m-%d')}

This is a direct test message.
If you receive this, WhatsApp is working!"""

    print("Message:")
    print(message)
    print("=" * 50)

    try:
        print("Starting PyWhatKit...")
        print("Browser will open - watch for:")
        print("1. WhatsApp Web loads")
        print("2. Contact search")
        print("3. Message typing")
        print("4. Message sending")

        # Send with no auto-close so we can observe
        pwk.sendwhatmsg(phone, message, hour, minute, 10, False, 5)

        print("\nPyWhatKit completed!")
        print("Check if message was received...")

        # Ask for confirmation
        time.sleep(20)

        response = input("\nDid the message arrive? (y/n): ").strip().lower()

        if response == 'y':
            print("✓ SUCCESS: WhatsApp is working!")

            # Close the tab
            try:
                import pyautogui
                pyautogui.hotkey('ctrl', 'w')
                print("✓ Tab closed")
            except:
                print("Could not auto-close tab")

            return True
        else:
            print("✗ Message not received")
            return False

    except Exception as e:
        print(f"Error: {str(e)}")
        return False

if __name__ == "__main__":
    import sys

    phone = "8810287862" if len(sys.argv) < 2 else sys.argv[1]
    success = simple_test(phone)

    if success:
        print("\n🎉 WhatsApp automation working!")
    else:
        print("\n❌ Need to troubleshoot WhatsApp")