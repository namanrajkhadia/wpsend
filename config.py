# Configuration settings
DOWNLOADS_PATH = r"C:\Users\khadiana\Downloads"
INCENTIVE_FILE_PATTERN = "Incentive"  # Will match Incentive.xls, Incentive(6).xls, etc.
ACCOUNT_MANAGER_FILE = "account_managers.xlsx"  # You'll need to provide this
LOGS_DIR = "logs"

# WhatsApp settings
WHATSAPP_DELAY = 10  # seconds between messages to avoid spam detection
USE_SELENIUM_WHATSAPP = False  # Set to True to use Selenium (faster after initial setup), False for PyWhatKit (more reliable)
USE_HEADLESS_WHATSAPP = False  # Set to True to use headless browser (runs in background), False for visible browser
USE_SMART_WHATSAPP = False     # Set to True to use smart hybrid approach (session persistence + reliable sending)
USE_FINAL_WHATSAPP = True      # Set to True to use final solution (session browser + manual control)
AUTO_CLOSE_WHATSAPP_TAB = False  # Set to True to auto-close WhatsApp tab after sending, False to leave it open

# Group messaging settings
# Note: Group messaging is now controlled via Group_Keywords column in Excel file
# Leave Group_Keywords empty in Excel to send to Phone_Number
# Fill Group_Keywords with 2-3 words to search for WhatsApp group
MESSAGE_TEMPLATE = """
ASIN Price Alert

ASIN: {asin}
Current Buybox Price: Rs.{buybox_price}
Best Deal Offer: Rs.{best_deal_offer}
Offered By: {best_deal_seller}

Action Required: The buybox price is higher than the best deal offer.
Please review and take necessary action.

Thanks,
Automated Price Tracker
"""

# Brand-grouped message template
BRAND_MESSAGE_TEMPLATE = """
Price Alert - {brand}

{asin_details}

Action Required: The buybox prices are higher than the best deal offers for the above ASINs.
Please review and take necessary action.

Thanks,
Automated Price Tracker
"""