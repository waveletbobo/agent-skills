---
name: daily-video-batch-delivery-gate
description: "Daily video batch gate: confirm the current visual spec, write the comparison checklist, and reconcile the published version before scheduling the next item."
license: MIT
---

# Daily Video Batch Delivery Gate

## Confirm the reference before full production

- Read the current visual specification and task book at the start of the batch and use only that version for rendering.

- Refuse to render when no current specification is present and wait for the current version instead of reusing an older look.

- Compare the first item against the reference samples before producing the rest of the batch.

- Stop the batch when the first item uses the wrong picture form or voice even when its topic matches.

- Restart only after the corrected reference is written down in plain terms that the batch can follow.

- After the user rejects a sample, stop producing new variants from the same rejected wording.

- Dissect the high playback originals the user trusts into a written frame level specification before rendering again.

- Render the next sample only from that written specification and name the specification when you deliver the sample.

## Write the comparison checklist first

- Write a comparison checklist file before producing any video in the batch.

- Record each borrowed advantage with its source sample and the exact position where it will appear in its video.

- Treat a batch without that file as not ready for delivery even when every video file exists.

- Deliver the checklist mapping with the videos so each advantage can be traced to a position.

## Guard the plan against stale instructions

- Read the checklist header at the start of every batch and check its date and its cancellation notes.

- Remove or mark every withdrawn item in the header before any worker reads the checklist.

- Refuse to execute a withdrawn rework when it appears only in an older section of the checklist.

- Rewrite the header with the current execution scope before restarting a stopped batch.

## Format titles and hold the exact scope

- Keep each title separate from body copy and short enough to read at a glance.

- Limit each title to about 16 characters.

- Write every number in a title with Arabic numerals only.

- Keep spoken number words in the spoken script only and never copy a spoken number form into a title.

- Check every title for length and number form before delivery and rewrite any title that fails either check.

- Test each title before production and require a question or a named cost to the viewer instead of narration of your own process.

- Rewrite any title that only narrates the topic and keep the length and numeral checks after the rewrite.

- Deliver at most three items in one day, including any items you add, and queue any items beyond three for later days.

- Treat a request for more items as a count request only and not as an override of the cap.

- State the distribution cost before you accept an explicit user override of the cap and record that override.

- Stagger items in one day by about half a day and never pile unconfirmed items into the same day as the confirmed set.

- Order the day by prior data and put the strongest retention item first instead of last.

- Decide the next item from the previous item's published data and do not add a same day catch up pile when a slot is missed.

- Read the creator centre list in full before you schedule or report the next item and match each published title and publish time against the file you delivered.

- Treat the published item as the version that went live and never schedule a redo of it in the same slot when the published version is the one you already voided.

- Tell the user plainly when a voided version is already live and move the next item up instead of promising the redo for that slot.

- Keep an item whose 24 hour data is still unconfirmed out of the same publishing slot as the day's confirmed set.

- Replace an earlier set when the user changes the count instead of adding the new items to the old set.

- Never repost an item the user already has unless the user asks for that item again.

## Deliver from disk truth as one handoff

- Recheck the files on disk before reporting a batch as failed.

- Confirm each file exists and its checksum and duration match the batch record before telling the user about a failure.

- Report only the step that actually failed when the files are present and deliver those files in the same message.

- Deliver the videos and the copy together in one handoff with a separate clean copy block for each video.

- Give a per title status that names the file and the copy so the user never has to chase the missing half.

- When the visual direction stays unsettled, fill that day from verified stock on the same day instead of leaving the day empty.

- Choose stock items that already have a finished video and a designed cover and matching copy.

- Label the stock set as a stock fill and keep the frozen new work out of that handoff.

- Deliver the stock set before the user has to ask why nothing was published that day.

## Refill an emptied scheduled slot in the same round

- Treat every deletion, cancellation or failed scheduling attempt as an emptied slot that needs a refill decision in the same round. Never leave the slot empty while you wait for a later batch.

- Search verified stock first, including items already prepared for a later day. Move the strongest passed item forward when its title, cover, copy and tags are complete.

- Upload the refill and set the platform schedule in the same window that holds the login. Read back the scheduled item identity and its scheduled time from the creator centre before you count the slot filled.

- Start an expedited replacement in the same round when no passed stock exists. Name the exact acceptance item still missing and the time by which the slot will be filled.

- Use the rule against filler only to reject an item that failed acceptance. Never use it as a reason to skip the stock search or leave a refillable slot empty.

## Check the copy set item by item

- Check the topic tags for every item in the batch before you deliver the batch and treat an item with no tags as not ready for delivery.

- List the tags for each item in the handoff beside its title and file so a missing set shows at once.

- Check every other copy piece for the same item in the same pass and hold the item when any piece is missing instead of delivering the rest and promising the missing piece later.

- Recheck the tags after any rewrite of the copy and do not rely on an earlier pass once the copy has changed.

## Available connectors

- Use your agent's connector search to find other connectors and your agent's skill search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with your agent platform's custom-connector setup flow, or build a custom connector.

## Alternatives for better results

- Run the narrated video subtitle and voice check before this delivery gate when the batch uses spoken narration.

- Use a single item batch when the reference is new or uncertain so a mismatch costs one item instead of a full batch.
