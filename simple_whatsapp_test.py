import pywhatkit as pwk
from datetime import datetime, timedelta

def test_whatsapp_simple():
    phone = "+918810287862"
    message = "Simple test from ASIN Price Tracker"

    # Get current time + 3 minutes
    now = datetime.now() + timedelta(minutes=3)
    hour = now.hour
    minute = now.minute

    print(f"Sending test message to {phone}")
    print(f"Scheduled for: {hour:02d}:{minute:02d}")
    print("WhatsApp Web will open in your browser...")

    try:
        pwk.sendwhatmsg(phone, message, hour, minute, 8, True, 5)
        print("Message sent successfully!")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_whatsapp_simple()