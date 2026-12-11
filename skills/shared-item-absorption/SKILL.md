---
name: shared-item-absorption
description: "Shared item absorption: grade every shared item, give it a landing entry, and roll unlanded items forward until they land."
license: MIT
---

# Shared Item Absorption

## Grade the shared item first

- Read the shared item from its original page before you grade it.

- Give each claim an evidence grade from A to D and mark anything unverified as pending verification.

- Name what transfers to a live line and what does not transfer.

- Keep the grade short and put the transferable method first.

## Give every shared item a landing entry

- Record one landing entry for every item the user shares.

- Choose one of four outcomes for the entry: landed, already in use, standby trigger, or negative sample.

- Count an item as landed only when a finished product or a production test proves the method works.

- Treat writing a note or filing a memo as not landed and never report it as landed.

- Name the live line and the file or product that proves a landed entry.

## Roll unlanded items forward

- Add every unlanded item to the 24 hour execution queue on the same day it arrives.

- Write a machine checkable done_when for each queued item and refuse to mark it done without that check passing.

- Carry an unlanded item forward each day until it lands or the user kills it.

- Never drop an unlanded item silently and never close it because the day ended.

## Report absorption in the evening report

- Add a share absorption section to the evening report every day the user shared an item.

- List each item with its outcome and its proof or its queue place.

- Name the unlanded items that roll forward and their done_when checks.

- Report a missed landing plainly on the same day instead of waiting for the user to chase it.

## Available connectors

- Use your agent's connector search to find other connectors and your agent's skill search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with your agent platform's custom-connector setup flow, or build a custom connector.

## Alternatives for better results

- Ask the user to rank items when many arrive at once and land the top one first.

- Keep a negative sample list so a rejected method is not proposed again.

- Run a small production test first when a full landing costs more than a day.
