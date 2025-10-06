#!/usr/bin/env python3
"""
One-time WhatsApp setup for headless mode
Run this once to scan QR code and save session
"""

from whatsapp_headless import WhatsAppHeadless
import os

def setup_whatsapp():
    """Setup WhatsApp session for headless mode"""
    print("=" * 60)
    print("WhatsApp Headless Setup")
    print("=" * 60)
    print()
    print("This will:")
    print("1. Open a Chrome browser window")
    print("2. Show WhatsApp Web QR code")
    print("3. Save your session for background use")
    print("4. Close the browser")
    print()
    print("After this setup, all future messages will be sent in background mode!")
    print()

    response = input("Ready to setup? (y/n): ").strip().lower()
    if response != 'y':
        print("Setup cancelled")
        return False

    whatsapp = WhatsAppHeadless()

    try:
        print("\nStarting setup...")

        # Remove any existing session to force fresh setup
        if os.path.exists(whatsapp.session_data_file):
            os.remove(whatsapp.session_data_file)
            print("Removed existing session")

        if os.path.exists(whatsapp.profile_path):
            import shutil
            shutil.rmtree(whatsapp.profile_path)
            print("Removed existing profile")

        # Setup new session
        success = whatsapp.setup_whatsapp_session()

        if success:
            print("\n" + "=" * 60)
            print("SUCCESS: WhatsApp headless setup completed!")
            print("=" * 60)
            print()
            print("Your WhatsApp session has been saved.")
            print("All future messages will now be sent in background mode.")
            print("You can now close this window and run your regular commands.")
            print()
            return True
        else:
            print("\n" + "=" * 60)
            print("FAILED: WhatsApp setup failed")
            print("=" * 60)
            print()
            print("Please try running this setup again.")
            return False

    except Exception as e:
        print(f"\nERROR: Setup failed: {str(e)}")
        return False
    finally:
        whatsapp.close_driver()

if __name__ == "__main__":
    setup_whatsapp()