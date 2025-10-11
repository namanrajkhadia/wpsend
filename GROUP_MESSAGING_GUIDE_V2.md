# WhatsApp Group Messaging Guide v2.0

## Overview
Send WhatsApp alerts to groups instead of individual phone numbers, with full control from your Excel file.

## Key Concept

**One Brand, Multiple Groups** - The same brand (e.g., "Zlade") can have different groups:
- Zlade VIP
- Zlade Team A
- Zlade Team B

Each ASIN can specify which group to use via **Group_Keywords** column.

## Excel File Structure

### Required Columns:
| Column | Required | Purpose |
|--------|----------|---------|
| **ASIN** | Yes | Product identifier |
| **Brand** | Yes | Used in message template |
| **Account_Manager** | Yes | For reference |
| **Phone_Number** | Yes | Fallback if group fails |
| **Group_Keywords** | Optional | 2-3 words to find group |

### Example Data:

```
ASIN        | Brand | Manager | Phone        | Group_Keywords
------------|-------|---------|--------------|------------------
B0FDKYHTYM  | Zlade | Naman   | +9188102...  | Zlade VIP
B018LLT596  | Zlade | Naman   | +9188102...  | Zlade VIP
B0153FDCCY  | Zlade | Naman   | +9188102...  | Zlade Team A
B0BY9CKX94  | Sony  | Sarah   | +9198765...  | Sony Alerts
B0DM9BCNG1  | LG    | John    | +9198776...  |
```

### What Happens:

1. **Zlade VIP Group** - Receives ONE message with:
   - Brand: Zlade
   - 2 ASINs (B0FDKYHTYM, B018LLT596)

2. **Zlade Team A Group** - Receives ONE message with:
   - Brand: Zlade
   - 1 ASIN (B0153FDCCY)

3. **Sony Alerts Group** - Receives ONE message with:
   - Brand: Sony
   - 1 ASIN (B0BY9CKX94)

4. **John's Phone (+9198776...)** - Receives ONE message with:
   - Brand: LG
   - 1 ASIN (B0DM9BCNG1)

## Message Grouping Logic

Messages are grouped by: **Brand + Group_Keywords**

### Example Grouping:

| Brand | Group_Keywords | ASINs | Target |
|-------|----------------|-------|--------|
| Zlade | Zlade VIP | 2 | Group: "Zlade VIP" |
| Zlade | Zlade Team A | 1 | Group: "Zlade Team A" |
| Sony | Sony Alerts | 1 | Group: "Sony Alerts" |
| LG | (empty) | 1 | Phone: +9198776... |

**Result**: 4 separate messages to 4 different targets.

## Setup Instructions

### Step 1: Add Group_Keywords Column

Run this helper script:
```bash
python add_group_keywords.py
```

This will:
- Add Group_Keywords column to your existing file
- Create automatic backup
- Show preview before saving

### Step 2: Fill Group Keywords in Excel

Open `account_managers.xlsx` and fill Group_Keywords:

**Tips for Group Keywords:**
- Use 2-3 distinctive words
- Match how the group appears in WhatsApp
- Examples:
  - "Zlade VIP" ✓
  - "Team A Zlade" ✓
  - "vip" ✗ (too vague)
  - "The Zlade VIP Team Group Chat" ✗ (too long)

### Step 3: Test Group Messaging

Test with a single group first:
```bash
python main.py --mode test-group --group "Zlade VIP"
```

Or use the dedicated test script:
```bash
python test_group_message.py
```

### Step 4: Run Production

```bash
python main.py --mode once
```

## How Group Search Works

When you specify `Group_Keywords = "Zlade VIP"`:

1. System opens WhatsApp Web
2. Searches for "Zlade VIP" in the search box
3. Clicks first matching result
4. Sends the message

**If group not found**: Automatically falls back to Phone_Number.

## Message Template

All messages use the BRAND_MESSAGE_TEMPLATE from config.py:

```
Price Alert - {brand}

{asin_details}

Action Required: The buybox prices are higher than...
```

**{brand}** is filled from the Brand column - that's why it's required!

## Real-World Examples

### Scenario 1: Single Brand, Multiple Groups

You have "Zlade" brand with VIP clients and regular clients:

```
ASIN       | Brand | Group_Keywords
-----------|-------|------------------
B09ABC123  | Zlade | Zlade VIP
B09DEF456  | Zlade | Zlade VIP
B09GHI789  | Zlade | Zlade Regular
B09JKL012  | Zlade | Zlade Regular
```

Result:
- "Zlade VIP" group gets 1 message with 2 ASINs
- "Zlade Regular" group gets 1 message with 2 ASINs
- Both messages show "Brand: Zlade" in template

### Scenario 2: Mixed Groups and Phones

```
ASIN       | Brand | Phone       | Group_Keywords
-----------|-------|-------------|------------------
B09ABC123  | Zlade | +9188102... | Zlade VIP
B09DEF456  | Sony  | +9198765... | Sony Team
B09GHI789  | LG    | +9198776... |
```

Result:
- "Zlade VIP" group gets Zlade message
- "Sony Team" group gets Sony message
- +9198776... phone gets LG message

### Scenario 3: All to One Group

```
ASIN       | Brand  | Group_Keywords
-----------|--------|------------------
B09ABC123  | Zlade  | All Brands
B09DEF456  | Sony   | All Brands
B09GHI789  | LG     | All Brands
```

Result:
- "All Brands" group gets 3 separate messages:
  - One for Zlade (brand in template)
  - One for Sony (brand in template)
  - One for LG (brand in template)

## Fallback Behavior

If group send fails (group not found, no permission, etc.):

1. System logs the error
2. Automatically tries Phone_Number instead
3. Logs indicate "fallback" was used
4. Message still gets delivered

Check logs at: `logs/whatsapp.log`

## Troubleshooting

### Problem: Group Not Found

**Error**: "Group 'Zlade VIP' not found"

**Solutions**:
1. Check spelling in Group_Keywords column
2. Verify you're a member of the group
3. Try shorter keywords (e.g., "Zlade VIP" instead of "The Zlade VIP Team")
4. Search manually in WhatsApp Web first to confirm group name

### Problem: Messages Not Grouping

**Issue**: Each ASIN gets separate message

**Check**:
- Are Brand values exactly the same? (case-sensitive)
- Are Group_Keywords exactly the same? (case-sensitive)
- Extra spaces can cause mismatches

**Fix**: Ensure exact matches in Excel:
```
✓ "Zlade" and "Zlade" = same
✗ "Zlade" and "Zlade " = different (extra space)
✗ "zlade" and "Zlade" = different (case)
```

### Problem: Wrong Brand in Message

**Issue**: Message shows wrong brand name

**Check**: Brand column in Excel must be filled correctly for each ASIN.

The message template uses `{brand}` from the Brand column!

## File Management

### Backup Your Data

Before making changes:
```bash
# Helper script creates automatic backup
python add_group_keywords.py
```

Or manual backup:
```bash
cp account_managers.xlsx account_managers_backup.xlsx
```

### View Current Configuration

```bash
python -c "import pandas as pd; df = pd.read_excel('account_managers.xlsx'); print(df.groupby(['Brand', 'Group_Keywords']).size())"
```

This shows how messages will be grouped.

## Testing Checklist

Before going live:

- [ ] Run `python add_group_keywords.py`
- [ ] Fill Group_Keywords in Excel for groups
- [ ] Leave Group_Keywords empty for phone numbers
- [ ] Verify Brand column is filled for all ASINs
- [ ] Test one group: `python main.py --mode test-group --group "Test Group"`
- [ ] Check WhatsApp Web is logged in
- [ ] Verify you're a member of all target groups
- [ ] Review logs: `logs/whatsapp.log`
- [ ] Run production: `python main.py --mode once`

## Advanced Usage

### Same ASIN, Different Groups

If you want the same ASIN to go to multiple groups, add duplicate rows:

```
ASIN       | Brand | Group_Keywords
-----------|-------|------------------
B09ABC123  | Zlade | Zlade VIP
B09ABC123  | Zlade | Zlade Regular
```

Result: ASIN B09ABC123 sends to both groups.

### Priority Routing

Route high-value ASINs to VIP group:

```
ASIN       | Brand | Group_Keywords      | Manager
-----------|-------|---------------------|--------
B09ABC123  | Zlade | Zlade VIP           | High Priority
B09DEF456  | Zlade | Zlade Standard      | Normal
```

## Migration from Phone-Only

If you currently use phone numbers only:

### Step 1: Keep Current Setup Working

Don't fill Group_Keywords column yet. System will use phone numbers (existing behavior).

### Step 2: Test One Group

```bash
# Add column
python add_group_keywords.py

# In Excel: Add group keywords for just 1-2 test ASINs
# Leave others empty

# Test
python main.py --mode once
```

### Step 3: Expand Gradually

Add more Group_Keywords as you verify each group works.

## Files Reference

- `account_managers.xlsx` - Your data file (REQUIRED)
- `add_group_keywords.py` - Helper to add column
- `test_group_message.py` - Test script
- `logs/whatsapp.log` - Detailed logs
- `logs/sent_messages.csv` - Message history

## Quick Commands

```bash
# Add Group_Keywords column
python add_group_keywords.py

# Create fresh template
python main.py --mode setup

# Test group
python main.py --mode test-group

# Test phone (original)
python main.py --mode test --phone "+919876543210"

# Run production
python main.py --mode once

# Continuous monitoring
python main.py --mode monitor
```

## Summary

✓ **Brand column** - REQUIRED for message template
✓ **Group_Keywords column** - Optional, for group messaging
✓ **Grouping** - By Brand + Group_Keywords
✓ **Fallback** - Automatic to Phone_Number if group fails
✓ **Multiple groups** - Same brand can have different groups
✓ **All in Excel** - No config.py changes needed

---

**Questions?** Check `logs/whatsapp.log` for detailed execution logs.
