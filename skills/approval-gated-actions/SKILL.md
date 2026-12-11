---
name: approval-gated-actions
description: "Approval-gated actions: confirm the user is online and ready before firing a time-limited confirmation card, and name the exact action it approves."
license: MIT
---

# Approval Gated Actions

## Confirm the user is ready before you fire the card

- Ask the user to confirm they are online and ready in the same session before you start any action that needs a time limited confirmation card.

- Fire the card only after that confirmation arrives and name the exact action the card approves so the user recognises it at once.

- Keep the message that carries the card short and give one click only instead of bundling an explanation with it.

## Wait for the confirmation instead of re-firing blind

- Wait for the user to confirm and do not re-fire the same card when it expires unseen.

- Switch to another route and report the switch when the card expires or the user may not have seen it.

- Record what the card approved and when it was confirmed so a later check can tell the approved action from an unapproved one.

## Available connectors

- Use your agent's connector search to find other connectors and your agent's skill search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with your agent platform's custom-connector setup flow, or build a custom connector.

## Alternatives for better results

- Prepare everything the card needs before you ask the user to confirm so the card can fire at once when they say yes.

- Do the preparation first and ask for confirmation last so the wait between the user saying yes and the card firing stays short.
