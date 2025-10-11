# What's New - Group Messaging Feature

## Quick Summary

Your WhatsApp automation now supports **sending messages to WhatsApp groups**! 🎉

## Key Updates

### 1. Template Updated ✓
- **Brand column**: Already exists in your file
- **Group_Name column**: Optional - can be added with `python add_group_column.py`

Your current `account_managers.xlsx` structure:
```
ASIN | Account_Manager | Phone_Number | Brand
```

Updated template (optional):
```
ASIN | Brand | Account_Manager | Phone_Number | Group_Name
```

### 2. Configuration (config.py)

**New settings added:**
```python
# Enable group messaging
USE_GROUP_MESSAGING = False  # Set to True to enable

# Map brands to groups
GROUP_MAPPINGS = {
    'Ultracare Pro': 'Ultracare Team Group',
    'Sony': 'Sony Alerts',
    # Add your brand → group mappings here
}
```

### 3. Quick Start

**Test group messaging:**
```bash
python test_group_message.py
# or
python main.py --mode test-group
```

**Enable for production:**
1. Edit `config.py`:
   ```python
   USE_GROUP_MESSAGING = True
   GROUP_MAPPINGS = {
       'Ultracare Pro': 'Your WhatsApp Group Name'
   }
   ```

2. Run normally:
   ```bash
   python main.py --mode once
   ```

## Files Added/Modified

### New Files
- `test_group_message.py` - Standalone group messaging test
- `add_group_column.py` - Helper to add Group_Name column
- `GROUP_MESSAGING_GUIDE.md` - Complete documentation
- `WHATS_NEW.md` - This file

### Modified Files
- `whatsapp_final.py` - Added group messaging methods
- `config.py` - Added USE_GROUP_MESSAGING and GROUP_MAPPINGS
- `main.py` - Added test-group mode and updated template

## How It Works

### Priority Order for Message Routing:

1. **Per-ASIN Group** (if Group_Name column exists and is filled)
   - Send to specific group in Group_Name column

2. **Brand Mapping** (if USE_GROUP_MESSAGING = True and brand in GROUP_MAPPINGS)
   - Send to group mapped in config.py

3. **Individual Phone** (default fallback)
   - Send to Phone_Number column

### Example Scenarios

**Scenario 1: All Ultracare Pro ASINs to one group**
```python
# config.py
USE_GROUP_MESSAGING = True
GROUP_MAPPINGS = {
    'Ultracare Pro': 'Ultracare Team'
}
```
Result: All Ultracare Pro ASINs → "Ultracare Team" group

**Scenario 2: Mixed (some groups, some individuals)**
```python
# config.py
USE_GROUP_MESSAGING = True
GROUP_MAPPINGS = {
    'Ultracare Pro': 'Ultracare Team',
    'Sony': 'Sony Team'
}
```
Result:
- Ultracare Pro ASINs → "Ultracare Team" group
- Sony ASINs → "Sony Team" group
- Other brands → Individual phone numbers

**Scenario 3: Keep everything as individual messages**
```python
# config.py
USE_GROUP_MESSAGING = False
```
Result: All messages → Individual phone numbers (current behavior)

## Your Current Setup

Based on your `account_managers.xlsx`:
- **Brand**: Ultracare Pro
- **Manager**: Naman
- **Phone**: 918810287862

**To send Ultracare Pro alerts to a group:**

1. Edit `config.py`:
   ```python
   USE_GROUP_MESSAGING = True
   GROUP_MAPPINGS = {
       'Ultracare Pro': 'Your Group Name Here'  # Exact name from WhatsApp
   }
   ```

2. Test first:
   ```bash
   python main.py --mode test-group --group "Your Group Name Here"
   ```

3. Run production:
   ```bash
   python main.py --mode once
   ```

## Testing

### Test Individual Message (existing feature)
```bash
python main.py --mode test --phone "+918810287862"
```

### Test Group Message (new feature)
```bash
python main.py --mode test-group --group "Test Group"
```

## Important Notes

⚠️ **Group names must match exactly as they appear in WhatsApp** (case-sensitive)

⚠️ **You must be a member of the group** to send messages

✓ **All existing functionality still works** - nothing breaks if you don't use groups

✓ **Easy to switch back** - just set `USE_GROUP_MESSAGING = False`

## Need Help?

1. **Full documentation**: See `GROUP_MESSAGING_GUIDE.md`
2. **Test first**: Always run `test_group_message.py` before production
3. **Check logs**: `logs/whatsapp.log` has detailed information
4. **Template update**: Run `python main.py --mode setup` for fresh template

## Quick Commands Reference

```bash
# Test group messaging
python test_group_message.py

# Test via main.py
python main.py --mode test-group

# Add Group_Name column to existing file
python add_group_column.py

# Create fresh template
python main.py --mode setup

# Run production (once)
python main.py --mode once

# Run production (continuous)
python main.py --mode monitor
```

---

**Questions?** Check `GROUP_MESSAGING_GUIDE.md` for comprehensive documentation.
