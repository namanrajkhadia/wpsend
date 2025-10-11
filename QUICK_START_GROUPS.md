# Quick Start: WhatsApp Group Messaging

## What Changed?

Your system can now send to **WhatsApp groups** using keywords from your Excel file!

## Your Excel File Needs:

```
ASIN | Brand | Account_Manager | Phone_Number | Group_Keywords
```

### The New Column: **Group_Keywords**

- **Fill it**: System searches WhatsApp for group with those keywords
- **Leave empty**: System sends to Phone_Number (original behavior)

## Example:

| ASIN | Brand | Phone | Group_Keywords |
|------|-------|-------|----------------|
| B0FDKYHTYM | Zlade | +9188102... | **Zlade VIP** |
| B018LLT596 | Zlade | +9188102... | **Zlade VIP** |
| B0153FDCCY | Zlade | +9188102... | **Zlade Team A** |
| B0BY9CKX94 | Sony | +9198765... | **Sony Alerts** |
| B0DM9BCNG1 | LG | +9198776... | *(empty)* |

### Result:
1. **"Zlade VIP" group** gets 1 message with 2 ASINs (B0FDKYHTYM, B018LLT596)
2. **"Zlade Team A" group** gets 1 message with 1 ASIN (B0153FDCCY)
3. **"Sony Alerts" group** gets 1 message with 1 ASIN (B0BY9CKX94)
4. **Phone +9198776...** gets 1 message with 1 ASIN (B0DM9BCNG1)

## Setup (3 Steps):

### 1. Add the Column

```bash
python add_group_keywords.py
```

### 2. Fill Group Keywords in Excel

Open `account_managers.xlsx`:
- Add 2-3 words in Group_Keywords column to identify groups
- Leave blank to use phone numbers

Example keywords:
- ✓ "Zlade VIP"
- ✓ "Team A"
- ✗ "vip" (too generic)

### 3. Test & Run

```bash
# Test a group
python main.py --mode test-group --group "Zlade VIP"

# Run production
python main.py --mode once
```

## Key Points:

✓ **Brand column is REQUIRED** (used in message template)

✓ **Multiple groups per brand** - "Zlade VIP", "Zlade Team A" both work

✓ **Automatic fallback** - If group not found, uses phone number

✓ **Messages are grouped** - All ASINs with same Brand + Group_Keywords = one message

✓ **Nothing breaks** - Leave Group_Keywords empty = original behavior (phone numbers)

## Common Scenarios:

### Scenario: All Zlade ASINs to one group

Fill Group_Keywords = "Zlade Team" for all Zlade rows

### Scenario: Zlade VIP and Zlade Regular

- Some rows: Group_Keywords = "Zlade VIP"
- Other rows: Group_Keywords = "Zlade Regular"

### Scenario: Keep using phone numbers

Leave Group_Keywords empty (blank)

## If Something Goes Wrong:

**Group not found?**
- Check spelling matches WhatsApp exactly
- Verify you're a member of the group
- Check logs: `logs/whatsapp.log`
- System will fallback to phone automatically

**Not grouping?**
- Make sure Brand + Group_Keywords are EXACTLY the same (case-sensitive)
- Check for extra spaces

## Full Documentation:

- `GROUP_MESSAGING_GUIDE_V2.md` - Complete guide
- `add_group_keywords.py --help` - Column helper details

## Your Current File:

You have:
- ✓ ASIN column
- ✓ Account_Manager column
- ✓ Phone_Number column
- ✓ Brand column

You need:
- ⚠️ Group_Keywords column (run `python add_group_keywords.py`)

---

**That's it!** Add the column, fill keywords, test, and run.
