# WhatsApp Group Messaging Guide

## Overview
Your ASIN Price Tracker now supports sending messages to WhatsApp groups in addition to individual phone numbers!

## What's New?

### New Features
1. **Send to WhatsApp Groups**: Messages can be sent to WhatsApp groups instead of individual numbers
2. **Brand-to-Group Mapping**: Configure which brands send alerts to which groups
3. **Flexible Configuration**: Easily switch between individual and group messaging
4. **Test Functionality**: Test group messaging before going live

## Excel Template Structure

Your `account_managers.xlsx` file should have these columns:

| Column | Required | Description |
|--------|----------|-------------|
| ASIN | Yes | Product ASIN code |
| Brand | Yes | Product brand (used for group mapping) |
| Account_Manager | Yes | Manager name |
| Phone_Number | Yes | Manager's phone with country code |
| Group_Name | Optional | Per-ASIN group override |

### Understanding Group_Name Column

The `Group_Name` column is **optional** and provides per-ASIN control:

- **If filled**: Message sent to that specific WhatsApp group
- **If empty**: Uses Brand → Group mapping from `config.py`
- **No mapping**: Falls back to individual `Phone_Number`

**Example:**

```
ASIN        | Brand | Phone        | Group_Name
------------|-------|--------------|------------------
B09ABC123   | Sony  | +9198765...  | Sony VIP Group   ← Uses this group
B09DEF456   | Sony  | +9198776...  |                  ← Uses config.py mapping
B09GHI789   | LG    | +9198787...  | LG Special       ← Uses this group
```

**Most users should use `config.py` mappings instead of the Group_Name column.**

### Adding Group_Name Column

If you want to add the optional Group_Name column to an existing file:

```bash
python add_group_column.py
```

This will:
- Add the Group_Name column if it doesn't exist
- Create a backup of your current file
- Preserve all existing data

Or create a fresh template:

```bash
python main.py --mode setup
```

## How to Use Group Messaging

### Step 1: Test Group Messaging

First, test that group messaging works with your WhatsApp setup:

```bash
# Option 1: Using the dedicated test script
python test_group_message.py

# Option 2: Using main.py with test-group mode
python main.py --mode test-group --group "Your Group Name"

# Option 3: Interactive mode
python main.py --mode test-group
```

The test will:
- Prompt you for the group name
- Show you the test message
- Ask for confirmation before sending
- Send a test message to the group
- Keep the browser open for verification

### Step 2: Configure Group Messaging

Edit `config.py` to enable group messaging:

```python
# Enable group messaging
USE_GROUP_MESSAGING = True

# Map brands to WhatsApp groups
GROUP_MAPPINGS = {
    'Brand1': 'Brand1 Team Group',
    'Brand2': 'Brand2 Managers',
    'Brand3': 'Brand3 Alert Group'
}
```

**Important Notes:**
- Group names must match **exactly** as they appear in WhatsApp
- Group names are case-sensitive
- You must be a member of the group to send messages

### Step 3: Run in Production

Once configured, run your tracker as usual:

```bash
# Run once
python main.py --mode once

# Continuous monitoring
python main.py --mode monitor
```

The system will automatically:
- Send messages to groups for brands configured in `GROUP_MAPPINGS`
- Fall back to individual phone numbers for brands not in the mapping

## How It Works

### Message Routing Logic

1. **Group Messaging Enabled** (`USE_GROUP_MESSAGING = True`):
   - If brand is in `GROUP_MAPPINGS` → Send to group
   - If brand is NOT in `GROUP_MAPPINGS` → Send to individual phone number

2. **Group Messaging Disabled** (`USE_GROUP_MESSAGING = False`):
   - All messages sent to individual phone numbers (original behavior)

### Example Configuration

```python
# config.py

# Enable group messaging
USE_GROUP_MESSAGING = True

# Brand-to-group mappings
GROUP_MAPPINGS = {
    'Sony': 'Sony Price Alerts',
    'Samsung': 'Samsung Team',
    'LG': 'LG Account Managers'
}
```

With this configuration:
- Sony ASINs → "Sony Price Alerts" group
- Samsung ASINs → "Samsung Team" group
- LG ASINs → "LG Account Managers" group
- Other brands → Individual phone numbers from Excel file

## Testing

### Test Individual Messaging (Original Feature)
```bash
python main.py --mode test --phone "+919876543210"
```

### Test Group Messaging (New Feature)
```bash
python main.py --mode test-group --group "Test Group"
```

## Troubleshooting

### Group Not Found Error
**Problem**: "Group 'XYZ' not found"

**Solutions**:
1. Check the group name spelling (must match exactly)
2. Make sure you're a member of the group
3. Try searching for the group manually in WhatsApp Web first
4. Group names are case-sensitive

### Message Not Sending
**Problem**: Message doesn't appear in group

**Solutions**:
1. Verify WhatsApp Web is logged in
2. Check that you have permission to send messages in the group
3. Ensure the browser automation isn't blocked
4. Try running the test script first

### Browser Closes Immediately
**Problem**: Browser window closes before you can verify

**Solutions**:
1. This is expected - the browser stays open for verification
2. Check `whatsapp_final.py` logs at `logs/whatsapp.log`
3. Verify `AUTO_CLOSE_WHATSAPP_TAB` is set to `False` in config.py

## File Changes Summary

### Modified Files
- `whatsapp_final.py`: Added group messaging methods
  - `send_message_to_group()`: Core group messaging functionality
  - `send_whatsapp_message_to_group()`: Wrapper method with session management
  - Updated `send_messages_to_managers()`: Now supports both individual and group messaging
  - Updated `send_test_message()`: Added `is_group` parameter

- `config.py`: Added group messaging configuration
  - `USE_GROUP_MESSAGING`: Enable/disable group messaging
  - `GROUP_MAPPINGS`: Brand-to-group name mapping

- `main.py`: Added group testing capability
  - New mode: `test-group`
  - New method: `test_whatsapp_group()`
  - Added `--group` command line argument

### New Files
- `test_group_message.py`: Standalone test script for group messaging
- `GROUP_MESSAGING_GUIDE.md`: This documentation file

## API Reference

### WhatsAppFinal Class Methods

#### `send_message_to_group(group_name, message)`
Send a message to a WhatsApp group.

**Parameters:**
- `group_name` (str): Exact name of the WhatsApp group
- `message` (str): Message text to send

**Returns:**
- `bool`: True if successful, False otherwise

#### `send_whatsapp_message_to_group(group_name, message)`
Main method for sending WhatsApp messages to groups with full session management.

**Parameters:**
- `group_name` (str): Exact name of the WhatsApp group
- `message` (str): Message text to send

**Returns:**
- `bool`: True if successful, False otherwise

#### `send_test_message(phone_or_group, test_message, is_group=False)`
Send a test message to either a phone number or group.

**Parameters:**
- `phone_or_group` (str): Phone number or group name
- `test_message` (str): Test message to send
- `is_group` (bool): If True, treat as group name; if False, treat as phone number

**Returns:**
- `bool`: True if successful, False otherwise

## Best Practices

1. **Test First**: Always test with `test_group_message.py` before production use
2. **Exact Names**: Use exact group names as they appear in WhatsApp
3. **Gradual Rollout**: Start with one or two groups, then expand
4. **Monitor Logs**: Check `logs/whatsapp.log` for detailed information
5. **Backup Plan**: Keep individual phone numbers in Excel file as fallback

## Migration from Individual to Group Messaging

### Step-by-Step Migration

1. **Keep existing setup working**
   - Don't change `USE_GROUP_MESSAGING` yet
   - Your current individual messaging still works

2. **Test group messaging**
   ```bash
   python test_group_message.py
   ```

3. **Configure one brand at a time**
   ```python
   GROUP_MAPPINGS = {
       'Brand1': 'Brand1 Group'  # Start with one
   }
   ```

4. **Enable group messaging**
   ```python
   USE_GROUP_MESSAGING = True
   ```

5. **Test in production**
   ```bash
   python main.py --mode once
   ```

6. **Add more brands gradually**
   ```python
   GROUP_MAPPINGS = {
       'Brand1': 'Brand1 Group',
       'Brand2': 'Brand2 Group',  # Add second
       'Brand3': 'Brand3 Group'   # Add third
   }
   ```

## Support

For issues or questions:
1. Check the logs in `logs/whatsapp.log`
2. Run the test script: `python test_group_message.py`
3. Verify your configuration in `config.py`
4. Review this guide

## Version History

- **v2.0** - Added group messaging support
  - Send to WhatsApp groups
  - Brand-to-group mapping
  - Flexible configuration
  - Test functionality

- **v1.0** - Original individual messaging
  - Send to phone numbers
  - Session-based authentication
  - Automated price alerts
