---
name: outreach-send-ledger
description: "Outreach send ledger: record every send in one append-only ledger per line, verify before counting, and recount before reporting."
license: MIT
---

# Outreach Send Ledger

## Record every send in one ledger

- Keep one append-only ledger file for each outreach line and record every send there on the day it goes out.

- Write one row per letter with the date, the channel, the recipient home or address, and the subject or thread.

- Append sends from every channel to the same ledger for that line and never keep a second count in chat, a report, or a separate list.

- Treat a send with no ledger row as unrecorded and add the row before you count it anywhere.

## Verify the send before you count it

- Check that the sending session is still alive before you start a batch and recheck it when a send stalls or returns an error.

- Confirm each letter in the sent mailbox or the provider outbox before you add its row to the ledger and treat a letter with no sent record as not sent.

- Record a blocked or expired attempt in a separate blocked list and never count it in the ledger total or report it as sent.

- Confirm you hold the sending session again after a rescan before you claim the batch can go out.

- Move a blocked batch to the other channel before its recipient window closes when the first channel cannot send and record the move in the ledger.

## Recount before you report

- Count the ledger rows from the file before you report any total and never report a total from memory or from a partial list.

- Reconcile the per channel subtotals against the grand total and check that every row belongs to the line you are reporting.

- Report the subtotal for each channel beside the grand total so a missing channel shows at once.

- Hold the report when the recount and a claimed total disagree and resolve the gap from the ledger before you send the report.

## Correct a wrong total in the same turn

- Correct a wrong total in the same turn you find it and name the old figure and the corrected figure side by side.

- Name the rows that explain the change, such as letters from a channel the earlier count left out.

- Update the ledger first when rows are missing and recount again before you report the corrected total.

- Never report a new total on top of an uncorrected one and never describe a corrected count as if it were the first count.

## Available connectors

- Use your agent's connector search to find other connectors and your agent's skill search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with your agent platform's custom-connector setup flow, or build a custom connector.

## Alternatives for better results

- Keep one ledger per line instead of one ledger for all lines so a missing channel in one line cannot hide inside another line total.

- Check the ledger against the sent mailbox when a channel count looks short instead of guessing which letters are missing.
