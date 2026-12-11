# Agent Skills — SKILL.md quality gates for AI agents

Installable agent skills and QA checklists for people who ship with an AI
coding or writing agent: release gates, approval gates, video QA, progress
reports and product red-teams. Portable `SKILL.md` method text, installed
with `npx skills add` — no scripts, no network calls and no credentials in
the skills themselves.

Ten installable quality-gate skills for AI agents: checks that run before
you ship, publish, send, or report — so defects are caught by a gate, not
by your buyer or your audience. Each skill is a self-contained `SKILL.md`
with a trigger description; install all ten or pick one.

## Find the gate by the problem

| You are trying to stop | Skill to install |
|---|---|
| An agent shipping a broken price, checkout or listing | `release-listing-truth-gate` |
| A time-limited approval card expiring unseen | `approval-gated-actions` |
| Status reports full of activity and no readback | `progress-report-preflight` |
| A product plan with no benchmark, funnel maths or kill line | `multi-round-product-argumentation` |
| Subtitle, voice and script drifting apart in a narrated video | `narrated-video-subtitle-voice-qa` |
| Rendering a video before the benchmark and storyboard pass | `video-preproduction-gate` |
| Saved articles and links that never become a landed change | `shared-item-absorption` |
| Yesterday's video defects repeating in today's batch | `daily-video-batch-delivery-gate` |
| Outreach counts nobody can recount from a ledger | `outreach-send-ledger` |
| A finished image or film judged by parameters, not by looking | `visual-delivery-acceptance-gate` |

## Install

Install all skills:

```bash
npx skills add \
  waveletbobo/agent-skills
```

Install one skill:

```bash
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  approval-gated-actions
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  daily-video-batch-delivery-gate
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  multi-round-product-argumentation
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  narrated-video-subtitle-voice-qa
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  outreach-send-ledger
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  progress-report-preflight
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  release-listing-truth-gate
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  shared-item-absorption
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  video-preproduction-gate
npx skills add \
  waveletbobo/agent-skills \
  --skill \
  visual-delivery-acceptance-gate
```

## Skills

- **[approval-gated-actions](skills/approval-gated-actions/SKILL.md)** — Approval-gated actions: confirm the user is online and ready before firing a time-limited confirmation card, and name the exact action it approves.
- **[daily-video-batch-delivery-gate](skills/daily-video-batch-delivery-gate/SKILL.md)** — Daily video batch gate: confirm the current visual spec, write the comparison checklist, and reconcile the published version before scheduling the next item.
- **[multi-round-product-argumentation](skills/multi-round-product-argumentation/SKILL.md)** — Multi-round product argumentation: fix a same-category benchmark, run funnel arithmetic, and red-team the plan before delivery, with a falsifiable kill line.
- **[narrated-video-subtitle-voice-qa](skills/narrated-video-subtitle-voice-qa/SKILL.md)** — Narrated video QA: pre-check the script for polyphones, compare script, subtitles and voice, then fix and re-verify.
- **[outreach-send-ledger](skills/outreach-send-ledger/SKILL.md)** — Outreach send ledger: record every send in one append-only ledger per line, verify before counting, and recount before reporting.
- **[progress-report-preflight](skills/progress-report-preflight/SKILL.md)** — Progress report preflight: reconcile fresh readback numbers, landed work, blockers and the exact next step before sending any status report.
- **[release-listing-truth-gate](skills/release-listing-truth-gate/SKILL.md)** — Release and listing truth gate: freeze the release manifest, remove silent failure paths, and prove the live buyer path, price, checkout and delivery before shipping.
- **[shared-item-absorption](skills/shared-item-absorption/SKILL.md)** — Shared item absorption: grade every shared item, give it a landing entry, and roll unlanded items forward until they land.
- **[video-preproduction-gate](skills/video-preproduction-gate/SKILL.md)** — Video preproduction gate: pass the learning table, benchmark layer and storyboard checks, and name the landed tool for each segment before rendering.
- **[visual-delivery-acceptance-gate](skills/visual-delivery-acceptance-gate/SKILL.md)** — Visual delivery acceptance gate: check finished images and films side by side against a named benchmark, with a full end-to-end watch and music source check.

## Where these skills come from

Every skill in this repo started as a public method or a failure we hit
ourselves, then got distilled into a decision procedure an agent can run:
when it fires, what it checks first, what counts as done, and what it must
never do. Not summaries. A summary tells you what someone said; a skill
tells your agent what to do next, and how to prove it worked.

The distillation rule we hold ourselves to:

1. **Public sources only, methods only.** Articles, talks, docs and our own
   post-mortems. No impersonation, no borrowed identity, no private material.
2. **Ground check before shipping.** Every claim in a distilled skill traces
   back to its source chapter; counts in the text must match the files on
   disk. If it does not reconcile, it does not ship.
3. **Index plus chapters, loaded on demand.** A 122 KB internal rulebook
   distills to a 14 KB index over 115 chapters in our own pipeline test
   (2026-12-11, ground check passed). Your agent loads the chapter it needs,
   not the whole book.
4. **Each use can improve the skill.** When a run exposes a missing check,
   the fix goes back into the skill text with the evidence that forced it,
   so the next run starts from the corrected rule.

Install one skill, run it on a real task, and read the receipt it makes
your agent produce. That receipt is the product.

## How the skills fire

Each `SKILL.md` carries a trigger description in its frontmatter. After
installing, you do not call a command: ask for the work the skill gates, and
a skills-aware agent loads the matching checklist before it acts. The skills
are method text only — no scripts, no network calls, no credentials.

## Worked examples

**A confirmation card is about to expire unseen**
(`approval-gated-actions`). You ask the agent to start an action that needs
a time-limited confirmation card. Instead of firing the card into an empty
room, the agent prepares everything first, asks you to confirm you are
online and ready, then fires one card that names the exact action it
approves. If the card still expires, it switches route and reports the
switch instead of blindly re-firing.

**You share an article and want it used, not filed**
(`shared-item-absorption`). The agent reads the original page, grades each
claim A to D, names what transfers to your live work, and records one of
four outcomes: landed, already in use, standby trigger, or negative sample.
Writing a note never counts as landed; only a finished product or a
production test does. Anything unlanded rolls forward daily with a
machine-checkable `done_when` until it lands or you kill it.

**A status report full of activity and no results**
(`progress-report-preflight`). Before writing, the agent re-reads the newest
source for every number, recounts totals from their underlying lists, and
separates landed work from dispatched or prepared work — zero is written
plainly when the result is zero. The report then opens with a judgment and
the gap in numbers, lists landed items with readback evidence, running
items one per line, blockers with the route change already started, and
closes with the next action and the readback that will prove it.

## Tools

Separate from the skills above (which stay method text only), `tools/` holds
small runnable programs, also MIT:

- [AI crawler blocked checker](tools/ai-crawler-checker/) — zero-dependency
  Node checker for whether OAI-SearchBot, PerplexityBot and Claude-SearchBot
  are allowed on a store's homepage and its product and collection paths.
  A fetch failure is reported as unverified, never as blocked.
- [SEO + AEO audit pack](tools/seo-aeo-audit-pack/) — zero-dependency
  Python audit (Chinese reports) that runs 38 checks on one page: basic SEO,
  content structure, performance, structured data, AEO quotability and
  agent-shopping signals. Local-file mode makes no network calls; URL mode
  requests only the page you give it plus that site's robots.txt and
  llms.txt. Checks it cannot measure — including a robots.txt that returns
  403, 429, 5xx or times out — are reported as untested and left out of the
  score, never counted as passes or failures; only 404/410 counts as a
  confirmed missing file. Ships with two example pages, their real run
  reports (MD, HTML and JSON), a robots.txt regression test and its own MIT
  LICENSE copy. It is a runnable tool, not one of the ten text-only skills
  above and not a verified `npx skills add --skill` install. It reads public
  page signals only: no rankings, no AI-mention measurement, no checkout test.

## Dated check (2026-12-11)

Index check run against this README on 2026-12-11: 10 skill links and 10
single-skill `--skill` install commands, matching the 10 directories under
`skills/`. The runnable tools in this repo were re-tested the same day:
`node test.cjs` in `tools/ai-crawler-checker/` printed `26/26 PASS`
(Node v24.22.1, offline tests), and the SEO + AEO audit pack re-ran both
bundled example pages byte-identical to the shipped reports (problem page
25/100 with 31 of 38 checks measured, complete page 31 of 31 measured
checks passing, 7 untested in local-file mode; Python 3.12.3), and its
robots.txt regression test printed `28/28 PASS` against a local HTTP server
(wildcard `Disallow: /` blocks every AI crawler without its own group, a
named group overrides the wildcard, `Disallow: /` with only `Allow: /$` or
`Allow: /blog/` still counts as site-wide blocking with the exceptions
listed in the report, redirects and empty files are read as they are,
403/timeout/5xx are untested, 404 is a confirmed missing file). The hosted version of that free checker is
at https://gate.wuqiongzhiwai.com/ai-crawler-checker?src=gh-agent-skills
(no signup).

## Free store audit checkers in the browser

Two of the checks behind these gates also run as hosted tools. No signup,
no email:

- [AI crawler checker](https://gate.wuqiongzhiwai.com/ai-crawler-checker?src=gh-agent-skills)
  — paste a store URL and see whether OAI-SearchBot, PerplexityBot and
  Claude-SearchBot are allowed on the homepage and on product and
  collection paths, with the robots.txt rule that decided each verdict.
  Same code as `tools/ai-crawler-checker/` in this repo.
- [Price mention checker](https://gate.wuqiongzhiwai.com/price-mention-checker?src=gh-agent-skills)
  — paste one product or pricing page and every machine-readable price on
  it comes back sorted into current offers, historical or compare-at
  mentions, and needs-review, next to the JSON-LD offer prices.

Run either checker before you install anything. If the verdicts match how
you want your agent to judge a page, the skills above put the same
discipline inside the agent.

## Related repo

- [waveletbobo/feedtricheck-scanner-mcp](https://github.com/waveletbobo/feedtricheck-scanner-mcp)
  — a local stdio MCP server that checks whether a Shopify or WooCommerce
  store is machine-readable, field by field: structured price against the
  visible price, stock, returns, shipping and reviews, reported as
  1 / 0 / null per product with no total score. Its `scan_store` tool needs
  an existing scanner API key; the skills and checkers in this repo need
  no key.

Links in this section were read back live on 2026-12-11. The install
path above was run the same day into a clean Claude Code project, in its
non-interactive form: one skill and then all ten, both installed and
listed by the CLI.


## License

MIT — see [LICENSE](LICENSE).
