#!/usr/bin/env python3
"""
Debug script to check what's happening with PyWhatKit and session
"""

import pywhatkit as pwk
import time
from datetime import datetime, timedelta
import os

def debug_pywhatkit_with_session(phone_number):
    """Debug PyWhatKit to see what's actually happening"""

    print("=" * 60)
    print("DEBUGGING PYWHATKIT WITH EXISTING SESSION")
    print("=" * 60)

    # Check if our session profile exists
    profile_path = os.path.abspath('whatsapp_profile')
    if os.path.exists(profile_path):
        print(f"✓ Chrome profile found at: {profile_path}")
        profile_contents = os.listdir(profile_path)
        print(f"✓ Profile contents: {profile_contents}")
    else:
        print("✗ No Chrome profile found")
        return False

    # Format phone
    if not phone_number.startswith('+'):
        if phone_number.startswith('91'):
            phone_number = '+' + phone_number
        else:
            phone_number = '+91' + phone_number

    print(f"📱 Testing with phone: {phone_number}")

    # Get send time
    now = datetime.now() + timedelta(minutes=1)
    hour = now.hour
    minute = now.minute

    print(f"⏰ Scheduled send: {hour:02d}:{minute:02d}")

    test_message = f"""DEBUG TEST - {datetime.now().strftime('%H:%M:%S')}

This is a test message to verify WhatsApp delivery.
If you receive this, the system is working!

Phone: {phone_number}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""

    print("\n" + "=" * 60)
    print("WHAT TO WATCH FOR:")
    print("=" * 60)
    print("1. Chrome should open WhatsApp Web")
    print("2. Check if it shows QR code (BAD) or chat interface (GOOD)")
    print("3. Watch if it searches for the contact")
    print("4. See if it types the message")
    print("5. Observe if it actually sends (Enter key)")
    print("\n")

    try:
        print("🚀 Starting PyWhatKit send...")
        print("👁️  WATCH THE BROWSER CAREFULLY!")

        # Send message without auto-closing to observe behavior
        pwk.sendwhatmsg(phone_number, test_message, hour, minute, 8, False, 3)

        print("\n" + "=" * 60)
        print("PYWHATKIT EXECUTION COMPLETED")
        print("=" * 60)

        # Give time to observe and ask user what they saw
        print("⏳ Waiting 30 seconds for observation...")
        for i in range(6):
            print(f"   {30 - i*5} seconds remaining...")
            time.sleep(5)

        print("\n" + "=" * 60)
        print("OBSERVATION QUESTIONS:")
        print("=" * 60)

        questions = [
            "Did Chrome open WhatsApp Web?",
            "Was WhatsApp already logged in (no QR code)?",
            "Did it find and click on the contact?",
            "Did it type the message in the chat box?",
            "Did it actually send the message (press Enter)?",
            "Was there any error message visible?"
        ]

        answers = {}
        for i, question in enumerate(questions, 1):
            print(f"{i}. {question}")
            # For automation, we'll just log the questions
            answers[question] = "OBSERVE_MANUALLY"

        print("\n" + "=" * 60)
        print("TROUBLESHOOTING TIPS:")
        print("=" * 60)
        print("If you saw:")
        print("• QR Code: Session not properly shared with PyWhatKit")
        print("• Contact not found: Number format or contact doesn't exist")
        print("• Message typed but not sent: Element targeting issue")
        print("• Nothing happened: PyWhatKit automation blocked")

        # Try to close tab
        try:
            import pyautogui
            print("\n🔧 Attempting to close WhatsApp tab...")
            pyautogui.hotkey('ctrl', 'w')
            time.sleep(1)
            print("✓ Tab closure attempted")
        except:
            print("⚠️ Could not auto-close tab")

        return True

    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        phone = sys.argv[1]
    else:
        phone = "8810287862"  # Default test number

    print(f"Testing PyWhatKit session with phone: {phone}")
    debug_pywhatkit_with_session(phone)