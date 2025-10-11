#!/usr/bin/env python3
"""
Test script for sending messages to WhatsApp groups
"""

import sys
from datetime import datetime
from whatsapp_final import WhatsAppFinal

def test_group_message(group_name, custom_message=None):
    """
    Test sending a message to a WhatsApp group

    Args:
        group_name: Name of the WhatsApp group (exactly as it appears in WhatsApp)
        custom_message: Optional custom message to send
    """

    print("=" * 60)
    print("WhatsApp Group Message Test")
    print("=" * 60)
    print(f"Target Group: {group_name}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    print()

    # Default test message
    if custom_message is None:
        test_message = f"""Test Message - ASIN Price Tracker

This is a test message to verify group messaging functionality.

Time: {datetime.now().strftime('%H:%M:%S')}
Date: {datetime.now().strftime('%Y-%m-%d')}

Group messaging is working correctly!

✓ Session-based authentication
✓ Automated group message sending
✓ No QR code required

This confirms the system is ready for production use."""
    else:
        test_message = custom_message

    print("Message to be sent:")
    print("-" * 60)
    print(test_message)
    print("-" * 60)
    print()

    # Confirm before sending
    response = input(f"Send this test message to group '{group_name}'? (y/n): ").strip().lower()

    if response != 'y':
        print("Test cancelled by user")
        return False

    # Initialize WhatsApp sender
    print("\nInitializing WhatsApp sender...")
    whatsapp = WhatsAppFinal()

    # Send message to group
    print(f"\nSending message to group: {group_name}")
    success = whatsapp.send_whatsapp_message_to_group(group_name, test_message)

    if success:
        print("\n" + "=" * 60)
        print("✓ SUCCESS!")
        print("=" * 60)
        print(f"Message successfully sent to group: {group_name}")
        print("Please check the group to verify the message was delivered.")
        print("The browser window will remain open for verification.")
        print()
        return True
    else:
        print("\n" + "=" * 60)
        print("✗ FAILED")
        print("=" * 60)
        print(f"Failed to send message to group: {group_name}")
        print("Please check:")
        print("  1. The group name is exactly as it appears in WhatsApp")
        print("  2. You are a member of the group")
        print("  3. WhatsApp Web is properly authenticated")
        print()
        return False

def main():
    print("""
    WhatsApp Group Messaging Test
    ==============================

    This script tests the group messaging functionality.

    Usage:
        python test_group_message.py

    You will be prompted to enter the group name.
    Make sure the group name matches exactly as shown in WhatsApp.
    """)

    # Get group name from user
    group_name = input("Enter WhatsApp group name: ").strip()

    if not group_name:
        print("Error: Group name cannot be empty")
        sys.exit(1)

    # Run test
    success = test_group_message(group_name)

    if success:
        print("\n🎉 Group messaging test completed successfully!")
        print("\nNext steps:")
        print("  1. To enable group messaging in production:")
        print("     - Edit config.py")
        print("     - Set USE_GROUP_MESSAGING = True")
        print("     - Add your brand-to-group mappings in GROUP_MAPPINGS")
        print("     - Example: GROUP_MAPPINGS = {'Brand1': 'Brand1 Team', 'Brand2': 'Brand2 Managers'}")
        print("\n  2. Run your main application:")
        print("     python main.py --mode once")
    else:
        print("\n❌ Group messaging test failed")
        print("Please review the error messages above and try again")

if __name__ == "__main__":
    main()
