# Sold-Out Listing Audit

Check whether a storefront's collection pages are still showing products
that cannot be bought, and sort each hit into exactly one fix.

> Disclosure: this skill was drafted with AI assistance from the author's
> own measurement notes. The numbers below are the author's measurements,
> dated 2026-12-12.

## Why

In nine non-overlapping sample batches of Shopify storefronts measured on
2026-12-12, sold-out items made up 9.4%-21.2% of listed products per batch,
and 21.6%-47.6% of sampled stores had at least one sold-out item still
listed. The latest batch measured 32/297 = 10.8% sold out, across
20/60 = 33.3% of stores. Report ranges across batches, never a single
batch's high value as the headline.

## Procedure

1. Open a collection page and take the first 10 listed products.
2. For each, record: title, price shown, and whether it can actually be
   added to cart (sold-out badge, disabled button, or variant unavailable).
3. Count sold-out / total with the denominator and date written next to
   every number. A rate without its denominator is not a finding.
4. Sort each sold-out hit into one of three fixes:
   - Restocking soon: sink it below in-stock items and add a
     back-in-stock notification.
   - Not restocking: hide it from the collection page.
   - In stock but shown sold out: check fulfillment location, inventory
     quantity, and shipping-zone rates before touching the listing.
5. Re-check after the fix and record the new count the same way.

## Rules

- Never cherry-pick the worst batch or the worst store as the headline.
- Structured-data price gaps need a clean denominator: exclude fee /
  protection-plan first items before calling a price "missing".
- A listing that displays a price but cannot be purchased is a finding;
  a listing with no price in structured data is a separate finding.
  Do not merge the two counts.
