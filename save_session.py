#!/usr/bin/env python3
"""
Save the current WhatsApp session
"""

import json
import os
import time

def save_session():
    """Save the session data"""
    try:
        # Save session info
        session_data = {
            'timestamp': time.time(),
            'status': 'logged_in',
            'profile_path': os.path.abspath('whatsapp_session_fresh')
        }

        os.makedirs('logs', exist_ok=True)

        # Save to session file
        with open('logs/whatsapp_session.json', 'w') as f:
            json.dump(session_data, f)

        print("Session data saved to logs/whatsapp_session.json")

        # Also update the main profile if possible
        main_profile = os.path.abspath('whatsapp_profile')
        fresh_profile = os.path.abspath('whatsapp_session_fresh')

        if os.path.exists(fresh_profile):
            print(f"Fresh profile exists at: {fresh_profile}")

            # Try to copy to main profile
            try:
                if os.path.exists(main_profile):
                    import shutil
                    shutil.rmtree(main_profile)

                import shutil
                shutil.copytree(fresh_profile, main_profile)
                print(f"Profile copied to: {main_profile}")

                # Update session to point to main profile
                session_data['profile_path'] = main_profile
                with open('logs/whatsapp_session.json', 'w') as f:
                    json.dump(session_data, f)

                print("Session updated to use main profile")

            except Exception as e:
                print(f"Could not copy profile: {str(e)}")
                print("Using fresh profile location")

        print("\nSession saved successfully!")
        print("\nYou can now test with:")
        print("python main.py --mode test --phone +918810287862")

        return True

    except Exception as e:
        print(f"Error saving session: {str(e)}")
        return False

if __name__ == "__main__":
    save_session()