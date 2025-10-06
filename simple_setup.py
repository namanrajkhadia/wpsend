#!/usr/bin/env python3
"""
Simple WhatsApp setup - just runs the setup automatically
"""

from whatsapp_headless import WhatsAppHeadless
import os

def auto_setup():
    """Auto setup WhatsApp session"""
    print("Starting WhatsApp headless setup...")

    whatsapp = WhatsAppHeadless()

    try:
        # Remove any existing session to force fresh setup
        if os.path.exists(whatsapp.session_data_file):
            os.remove(whatsapp.session_data_file)
            print("Removed existing session")

        if os.path.exists(whatsapp.profile_path):
            import shutil
            shutil.rmtree(whatsapp.profile_path)
            print("Removed existing profile")

        print("Opening browser for QR code scan...")
        success = whatsapp.setup_whatsapp_session()

        if success:
            print("SUCCESS: WhatsApp headless setup completed!")
            return True
        else:
            print("FAILED: Setup failed")
            return False

    except Exception as e:
        print(f"ERROR: {str(e)}")
        return False
    finally:
        whatsapp.close_driver()

if __name__ == "__main__":
    auto_setup()