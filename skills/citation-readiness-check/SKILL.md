---
name: citation-readiness-check
description: Check whether a product or content page is actually reachable and quotable by AI search crawlers before claiming AI visibility. Use before publishing AEO/GEO claims, after changing robots.txt, or when a page is indexed by search engines but never cited by AI answers.
---

# Citation readiness check

A page can rank in classic search and still be invisible to AI answers.
The usual causes are boring and mechanical: an AI crawler is blocked in
robots.txt, the answer-bearing text only exists after JavaScript runs,
or the page states claims without the concrete facts an answer engine
can quote. This check separates "we published it" from "a crawler can
fetch it, read it, and cite it" — with evidence for each step, not a
score invented from vibes.

> Disclosure: this document was drafted with AI assistance and reviewed
> before publishing. It contains no paid promotion.

## 1. Can the crawlers fetch it?

1. Fetch `robots.txt` from the live domain and read it as each named
   agent would. Check the groups for the AI crawlers you care about
   (for example GPTBot, ClaudeBot, PerplexityBot, Google-Extended)
   instead of assuming the `*` group tells the whole story.
2. Confirm the specific URL is not disallowed, and that checkout,
   account, and cart paths stay closed — opening everything to "help
   AI" is a security regression, not an optimization.
3. Request the page the way a crawler would: no login, no cookies.
   Record the status code, redirect chain, and final URL. A 200 that
   lands on a login wall or a geo-block page is a fail, whatever the
   status code says.

## 2. Is the answer in the raw HTML?

1. Read the raw HTML source, not the rendered browser view. The key
   claim, price, specification, or answer sentence must be present as
   text. If it only appears after client-side rendering, many crawlers
   will never see it.
2. Check that the title, meta description, canonical URL, and one clear
   `h1` agree with each other. Contradictory signals get the page
   summarized wrong or skipped.
3. If structured data is present, validate that it matches the visible
   text. Schema that promises a price or rating the page does not show
   is worse than no schema.

## 3. Is there something quotable?

Answer engines cite pages that state checkable facts. For each page,
confirm at least one of:

- a direct answer sentence in the first screen ("X costs Y", "X works
  with Z", "the limit is N"),
- a dated measurement or test result with its method,
- a comparison table with named alternatives and numbers,
- a named source for any statistic the page repeats.

If the page only contains adjectives ("fast", "powerful",
"industry-leading"), there is nothing to cite. Rewrite one section
into facts before doing anything else.

## 4. Verify, do not assume

1. After any fix, re-fetch robots.txt and the page, and record the new
   status and the exact lines that changed.
2. Query the AI surfaces you care about with the question the page
   answers. Record the date, the exact query, and whether your page
   was cited, mentioned without citation, or absent. Absence on day
   one is normal; absence with a blocked crawler is a bug.
3. Re-check on a schedule. Robots rules, templates, and CDN bot
   settings drift, and a page that was citable last month can be
   blocked today by an unrelated deploy.

## Reporting

Report four lines per page: fetch result per crawler group, raw-HTML
answer present or absent, quotable fact found (quote it), and the last
dated citation check. Never report "AI visibility improved" without
the dated query evidence behind it, and never guarantee citation —
readiness is controllable, citation is not.
