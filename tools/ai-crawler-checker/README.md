# Free AI crawler checker — robots.txt checker for ChatGPT, Perplexity and Claude search

Is ChatGPT blocked from your store? This free, zero-dependency Node tool
reads your live `robots.txt` (including a Shopify `robots.txt.liquid`
result) and tests OAI-SearchBot, PerplexityBot and Claude-SearchBot on your
homepage plus product and collection paths. Use it in the browser, no
signup: https://gate.wuqiongzhiwai.com/ai-crawler-checker?src=github-agent-skills
— or run the same code yourself below.

Free, MIT. Checks whether the three crawlers that build AI search indexes —
OAI-SearchBot (ChatGPT), PerplexityBot, Claude-SearchBot — are allowed on a
store's homepage **and** its product and collection paths, using the live
robots.txt. User-requested fetchers and training bots are reported separately;
training bots are never counted against you.

Why representative paths: a robots.txt can allow the homepage and lock
everything else (`Allow: /$` plus `Disallow: /`). A homepage-only checker
shows green while every product page is blocked. We verified that pattern on
a large public site on 2026-12-11.

Why four states: if robots.txt cannot be read (403, 429, timeout, HTML
fallback), the verdict is `unverified`, never "blocked". Our own scanner once
failed 418 stores on robots.txt and 411 of those were fetch failures, not
rules. That mistake is designed out here.

## Run it

```bash
node crawler-check.cjs example.com     # JSON verdict, Node 18+, zero dependencies
node test.cjs                          # offline tests
```

As a web endpoint:

```js
const {handle} = require('./crawler-check.cjs');
// mount handle(req, res) at GET /api/crawler-check?url=yourstore.com
```

`ai-crawler-checker.html` is the matching no-signup page (one file, no external
requests). The endpoint rate-limits to 20 checks per hour per client IP (socket address;
X-Forwarded-For is read only behind an explicit trusted-proxy switch), follows
at most 5 redirects and checks every hop's hostname plus all its DNS answers
against public address space (DNS can still change between lookup and fetch),
streams bodies with a 1 MB cap, echoes the final origin the rules were read
from, times out each fetch at 20 seconds and the whole check at 45. IPv6
literal inputs are not accepted; hostnames that resolve to IPv6 are checked.
On networks whose proxy answers DNS with fake IPs (commonly 198.18.0.0/15),
every host fails the public-address check and the verdict is unverified —
run it where DNS answers are real.

## Limits, stated plainly

robots.txt rules only. A CDN or firewall can still refuse a crawler this file
allows; confirm in your CDN logs. Rules are matched per RFC 9309
(longest match, allow wins ties, a crawler's own group replaces `*`).

## Dated test run (2026-12-11)

`node test.cjs` on Node v24.22.1, offline, printed `26/26 PASS`. Cases in
that run include: a crawler's own group beating a `*` block, homepage open
while store paths are blocked, longer Allow winning, 403 returning
`unverified` (never blocked), 404 treated as nothing blocked, the 21st
check in an hour rate-limited, spoofed `X-Forwarded-For` not escaping the
limit, and private, CGNAT and `.internal` hosts rejected. These are
offline rule and safety tests, not a live scan of any named store.

Hosted page: https://gate.wuqiongzhiwai.com/ai-crawler-checker?src=github-agent-skills

MIT license. No price, no checkout, no signup.
