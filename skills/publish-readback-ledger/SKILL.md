---
name: publish-readback-ledger
description: Verify that scheduled or published content actually went live. Use after any scheduled post, article, video, or listing release, and before reporting it as published.
---

# Publish readback ledger

A scheduler saying "queued" is not proof that anything went live. Tokens
expire, platforms reject media, and scheduled items silently drop. This
checklist separates three states that are easy to blur: **queued**,
**published**, and **verified live**.

> Disclosure: this document was drafted with AI assistance and reviewed
> before publishing. It contains no paid promotion.

## Before the scheduled time

1. Record the exact slot, timezone, platform, and content ID or draft ID.
2. Check when the publishing credential expires. If it expires before the
   slot, note whether the platform still publishes scheduled items with an
   expired token — platforms differ, so verify this once per platform and
   write the answer down instead of assuming.
3. Keep the local final file (video, image, text) with its size and hash.
   If the platform copy later looks wrong, you can prove which version was
   uploaded.

## At the slot

1. Wait a few minutes past the slot, then read the published list back from
   the platform (API, CLI, or the public page). Do not trust the scheduler
   UI alone.
2. Confirm the new item is present by ID, not just by title — titles get
   edited and duplicated.
3. Open the public permalink the way a stranger would. If it 404s or needs
   login, it is not verified live yet, whatever the dashboard says.
4. Check the rendered details a viewer actually sees: cover image, title,
   description, and any required labels (for example AI-content disclosure
   where the platform requires it). A missing label is an open item, not a
   detail to fix "later" without a record.

## Recording the result

Write one line per item with:

- slot and timezone
- content ID
- permalink
- verification time and method (API list, public page, dashboard)
- anything not yet verified, stated plainly

If a number could not be read back (views, likes, completion rate), write
"not retrieved" rather than estimating. A blank that says so is worth more
than a plausible number.

## Failure handling

- **Item missing after the slot:** check credential expiry first, then
  media rejection notices, then whether the schedule was ever saved. Fix
  one cause, re-verify, and record what it was.
- **Permalink dead but dashboard shows published:** treat as unpublished
  until a stranger can open it. Re-check after a short propagation window
  before re-posting, so you do not create duplicates.
- **Credential expired before the next slot:** renew it before the slot,
  not at the slot. Put the renewal in the calendar with the expiry time,
  in the timezone you actually work in.

## The rule

Report "published" only for items with a live permalink you have opened or
an ID you have read back from the platform's published list. Everything
else is "queued", "scheduled", or "unverified" — say which.
