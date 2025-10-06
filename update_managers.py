import pandas as pd

# Create updated account manager data with the real ASIN
data = {
    'ASIN': ['B08Z43RZPZ', 'B09ABC123', 'B09DEF456'],
    'Account_Manager': ['Your Name', 'John Doe', 'Jane Smith'],
    'Phone_Number': ['+918810287862', '+919876543211', '+919876543212']  # Using your real number for the real ASIN
}

df = pd.DataFrame(data)
df.to_excel('account_managers.xlsx', index=False)

print("Updated account_managers.xlsx with real ASIN:")
print(df)