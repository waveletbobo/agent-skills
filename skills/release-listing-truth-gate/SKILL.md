---
name: release-listing-truth-gate
description: "Release and listing truth gate: freeze the release manifest, remove silent failure paths, and prove the live buyer path, price, checkout and delivery before shipping."
license: MIT
---

# Release and Listing Truth Gate

## Freeze the release manifest

- Write the release manifest before you deploy or publish anything. Name the single source artifact, every route, asset, download file, copy surface and platform item that must change.

- Record the expected buyer visible result for each manifest item. Include the public URL or listing identity, the price and currency, the checkout entrance and the exact deliverable the buyer receives.

- List every duplicate copy or deployment surface that can serve an older version. Treat an unlisted copy as a release blocker until you either update it or prove it cannot receive buyer traffic.

- Split the release into the smallest independently shippable batches. Ship each batch that passes its checks and hold only the failed items instead of letting one blocker freeze the whole package.

## Remove silent failure paths

- Search the changed code and content for fallbacks that hide a missing asset, route, rule set or data source. Replace each silent fallback with a visible failure that stops the release or withholds the result.

- Return no score, grade or verdict when the input was unreachable, unparsed or matched no rules. Show the item as untested instead of converting missing evidence into a low score.

- Verify every referenced asset by requesting it from the same origin the buyer will use. A file that exists in the repository does not prove the live page can load it.

- Open each generated download and count its contents against the manifest. Check file names, byte sizes and that every promised file opens before you call the download ready.

## Reconcile bulk platform changes

- Capture the exact target list before a bulk edit, delisting, repricing or republication. Record each item identity and its starting state from the platform itself.

- Change one representative item first and read it back from the public or buyer facing surface. Continue the batch only when that item matches the manifest.

- Read the full target list back after the batch and reconcile it item by item. Stop and repair any non target change before you report the batch complete.

- Treat a backend status such as selling, published or scheduled as a claim to verify. Confirm the item also appears in public search or detail and can reach its purchase or viewing path.

## Prove the live buyer path

- Probe every changed live route after deployment and compare the response with the manifest. Check status, a distinctive content marker or hash, response time and the absence of stale copy.

- Walk the buyer path in a live browser session from discovery to the last step before payment. Confirm the buyer sees one consistent language, currency, price, call to action and deliverable description.

- Click every purchase, download, signup and primary action entrance on the live surface. Hold the release when an entrance is missing, points to the wrong item or ends at an error page.

- Repeat the live probes after any overwrite, copy sync or redeploy. A route that passed before a later write must pass again before it counts as landed.

- Report the release with the live evidence for each manifest item. Name every held item, its exact blocker and the next repair step, and never count local completion as a landed release.

## Available connectors

- Use your agent's connector search to find other connectors and your agent's skill search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with your agent platform's custom-connector setup flow, or build a custom connector.

## Alternatives for better results

- Release to one low risk surface first when several surfaces share the same artifact. Use its live readback to catch manifest errors before the wider rollout.

- Keep a known good artifact ready to restore when a live probe fails. Restoring the previous working version beats leaving a broken buyer path online while you debug.
