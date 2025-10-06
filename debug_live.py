#!/usr/bin/env python3
"""
Live debug - shows exactly what happens in WhatsApp Web
"""

import pywhatkit as pwk
from datetime import datetime, timedelta
import time

def debug_whatsapp_live(phone):
    """Debug with browser staying open for inspection"""

    print("=" * 60)
    print("LIVE WHATSAPP DEBUG")
    print("=" * 60)
    print()
    print("This will:")
    print("1. Open WhatsApp Web")
    print("2. Try to send a message")
    print("3. KEEP THE BROWSER OPEN for you to inspect")
    print()
    print("You can then manually check:")
    print("- Did it log into WhatsApp Web correctly?")
    print("- Did it find the contact?")
    print("- Did it type the message?")
    print("- Did it actually press Send?")
    print()

    # Format phone
    if not phone.startswith('+'):
        if phone.startswith('91'):
            phone = '+' + phone
        else:
            phone = '+91' + phone

    print(f"Target phone: {phone}")

    # Schedule for 2 minutes from now (more buffer time)
    now = datetime.now() + timedelta(minutes=2)
    hour = now.hour
    minute = now.minute

    print(f"Scheduled time: {hour:02d}:{minute:02d}")

    debug_message = f"""DEBUG TEST - {datetime.now().strftime('%H:%M:%S')}

Target: {phone}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

If you receive this message, WhatsApp automation is working!

This is a live debug test to verify delivery."""

    print()
    print("Message to send:")
    print("-" * 40)
    print(debug_message)
    print("-" * 40)
    print()

    try:
        print("Starting PyWhatKit (browser will stay open)...")
        print()
        print("WATCH THE BROWSER CAREFULLY:")
        print("1. Does WhatsApp Web load without QR code?")
        print("2. Does it search for the contact number?")
        print("3. Does it find and click on the contact?")
        print("4. Does it type the message in the chat box?")
        print("5. Does it actually click Send (Enter)?")
        print()

        # Send message with browser staying open (tab_close=False)
        pwk.sendwhatmsg(phone, debug_message, hour, minute, 10, False, 3)

        print("PyWhatKit execution completed!")
        print()
        print("=" * 60)
        print("MANUAL INSPECTION TIME")
        print("=" * 60)
        print()
        print("The browser should now be open with WhatsApp Web.")
        print("Please manually check the following:")
        print()
        print("1. Is WhatsApp Web logged in (no QR code)?")
        print("2. Did it open a chat with the contact?")
        print("3. Is the message visible in the chat?")
        print("4. Does the message show delivery status (single/double tick)?")
        print()
        print("Leave this script running and check the browser...")

        # Give time for manual inspection
        print("Waiting 60 seconds for your inspection...")
        for i in range(12):
            remaining = 60 - (i * 5)
            print(f"   Time remaining: {remaining} seconds")
            time.sleep(5)

        print()
        print("=" * 60)
        print("INSPECTION COMPLETE")
        print("=" * 60)
        print()
        print("Based on what you saw in the browser:")
        print("- If the message is in the chat with tick marks: SUCCESS!")
        print("- If no chat opened: Contact not found issue")
        print("- If chat opened but no message: Typing/sending issue")
        print("- If QR code appeared: Session issue")
        print()

        # Try to close the tab
        try:
            import pyautogui
            print("Attempting to close WhatsApp tab...")
            pyautogui.hotkey('ctrl', 'w')
            time.sleep(1)
            print("Tab closed")
        except:
            print("Could not auto-close tab - please close manually")

        return True

    except Exception as e:
        print(f"Error during debug: {str(e)}")
        return False

if __name__ == "__main__":
    import sys

    phone = "+918810287862" if len(sys.argv) < 2 else sys.argv[1]

    print(f"Live debugging WhatsApp send to: {phone}")
    print("This will help us see exactly what's happening...")
    print()

    debug_whatsapp_live(phone)