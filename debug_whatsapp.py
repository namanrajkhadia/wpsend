#!/usr/bin/env python3
"""
Debug WhatsApp sending to see what's actually happening
"""

import pywhatkit as pwk
import time
from datetime import datetime, timedelta

def debug_whatsapp_send(phone_number):
    """Debug WhatsApp sending with more visibility"""

    print(f"DEBUG: Debugging WhatsApp send to: {phone_number}")
    print("=" * 50)

    # Format phone number
    if not phone_number.startswith('+'):
        if phone_number.startswith('91'):
            phone_number = '+' + phone_number
        else:
            phone_number = '+91' + phone_number

    print(f"PHONE: Formatted phone: {phone_number}")

    # Get send time (1 minute from now)
    now = datetime.now() + timedelta(minutes=1)
    hour = now.hour
    minute = now.minute

    print(f"TIME: Scheduled send time: {hour:02d}:{minute:02d}")
    print(f"NOW: Current time: {datetime.now().strftime('%H:%M:%S')}")

    test_message = f"""DEBUG TEST MESSAGE

Sent from ASIN Price Tracker
Phone: {phone_number}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

If you receive this, WhatsApp automation is working!"""

    print(f"MESSAGE: Content:\n{test_message}")
    print("=" * 50)

    try:
        print("STARTING: PyWhatKit send...")
        print("WATCH: Browser should open WhatsApp Web")
        print("STEPS: The browser should:")
        print("   1. Open WhatsApp Web")
        print("   2. Search for the contact")
        print("   3. Type the message")
        print("   4. Send the message")

        # Send with verbose logging
        # Parameters: phone, message, hour, minute, wait_time, tab_close, close_time
        pwk.sendwhatmsg(phone_number, test_message, hour, minute, 8, False, 3)

        print("COMPLETED: PyWhatKit completed without errors")
        print("CHECKING: Now checking if message was actually sent...")

        # Wait and ask user to verify
        print("\n" + "=" * 50)
        print("MANUAL VERIFICATION NEEDED:")
        print(f"CHECK: Please check if the message was received on {phone_number}")
        print("WAIT: Wait 30 seconds then check...")

        for i in range(30, 0, -5):
            print(f"WAITING: {i} seconds for message delivery...")
            time.sleep(5)

        response = input("\nQUESTION: Did the message arrive? (y/n): ").strip().lower()

        if response == 'y':
            print("SUCCESS: Message was sent and received!")
            return True
        else:
            print("FAILURE: Message was not received")
            print("ISSUES: Possible problems:")
            print("   - WhatsApp Web not logged in")
            print("   - Contact number not found")
            print("   - Network/connection issues")
            print("   - Browser automation blocked")
            return False

    except Exception as e:
        print(f"ERROR: during sending: {str(e)}")
        return False

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        phone = sys.argv[1]
    else:
        phone = input("Enter phone number to test (e.g., 8810287862): ").strip()

    success = debug_whatsapp_send(phone)

    if success:
        print("\nSUCCESS: WhatsApp automation is working correctly!")
    else:
        print("\nFAILURE: WhatsApp automation needs troubleshooting")
        print("TRY: These steps:")
        print("   1. Open WhatsApp Web manually and ensure you're logged in")
        print("   2. Verify the phone number exists in your contacts")
        print("   3. Check your internet connection")
        print("   4. Try sending a message manually first")