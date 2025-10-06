#!/usr/bin/env python3
"""
Test script for brand grouping functionality
This demonstrates how messages are now grouped by brand instead of individual ASINs
"""

import pandas as pd
from whatsapp_sender import WhatsAppSender
from config import BRAND_MESSAGE_TEMPLATE

def test_brand_grouping():
    """Test the brand grouping functionality with sample data"""

    # Create sample data that simulates the processed incentive data
    sample_data = pd.DataFrame({
        'ASIN': ['B001', 'B002', 'B003', 'B004', 'B005'],
        'Account_Manager': ['Naman', 'Naman', 'Suniti', 'Naman', 'Suniti'],
        'Phone_Number': ['918810287862', '918810287862', '918810287863', '918810287862', '918810287863'],
        'Brand': ['Brand A', 'Brand A', 'Brand B', 'Brand C', 'Brand B'],
        'Buybox Price': [100, 150, 200, 120, 180],
        'Best Deal - Offer': [80, 120, 160, 90, 140],
        'Best Deal Offered By': ['Seller1', 'Seller2', 'Seller3', 'Seller4', 'Seller5']
    })

    print("Sample Data:")
    print(sample_data)
    print("\n" + "="*60)

    # Show how data will be grouped
    print("Brand Grouping Analysis:")
    grouped = sample_data.groupby(['Brand', 'Phone_Number', 'Account_Manager'])

    for (brand, phone, manager), group in grouped:
        print(f"\nGroup: Brand '{brand}' for {manager} ({phone})")
        print(f"ASINs in this group: {len(group)}")

        # Show what the message would look like
        asin_details = []
        for _, row in group.iterrows():
            detail = f"ASIN: {row['ASIN']}\nBuybox Price: Rs.{row['Buybox Price']}\nBest Deal: Rs.{row['Best Deal - Offer']}\nOffered By: {row['Best Deal Offered By']}"
            asin_details.append(detail)

        message = BRAND_MESSAGE_TEMPLATE.format(
            brand=brand,
            asin_details='\n\n'.join(asin_details)
        )

        print("Message that would be sent:")
        print("-" * 40)
        print(message)
        print("-" * 40)

    print("\nSummary:")
    print(f"Total ASINs: {len(sample_data)}")
    print(f"Total messages to be sent: {len(grouped)} (one per brand per manager)")
    print("24-hour limit: REMOVED - messages can be sent anytime")

if __name__ == "__main__":
    test_brand_grouping()