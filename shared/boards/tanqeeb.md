# Board adapter — Tanqeeb (per-country, Arabic-speaking markets)

<!-- verified: 2026-12-18 -->

<!-- hosts: per-country -->
<!-- script: none -->
<!-- countries: DZ EG PS SY YE -->
<!-- terms-read: unreadable · https://palestine.tanqeeb.com/ · 2026-12-10 -->
<!-- content: indeterminate · **re-measured 2026-12-18 16:50:14 UTC (the 60 s `Crawl-delay` honoured): `https://palestine.tanqeeb.com/` HTTP 202, 0 B, as on 2026-12-08 when the header said `x-amzn-waf-action: challenge`; HTTP only, no tab** · 2026-12-18 -->
<!-- content: indeterminate · all five hosts (palestine, algerie, egypt, syria, yemen) answer their root with HTTP 202, 0 bytes, `server: awselb/2.0` and `x-amzn-waf-action: challenge` — an AWS WAF challenge, never worked around (bound 2); the rules (200) open `/` to `*` · 2026-12-08 -->
<!-- content-2026-12-08-morning: indeterminate · palestine.tanqeeb.com now serves its rules (200), but its sitemap and its root still answer HTTP 202 with a 0-byte body; the other hosts as on 2026-09-05 · 2026-12-08 -->
<!-- witness: bin/fetch-body.py, declared client, one root read per host, 2026-12-08 15:14:41Z–15:18:45Z (Crawl-delay 60 s honoured); provenance kept the header since #1716 -->

**The terms**, 2026-12-10: not readable. The five hosts answered an AWS challenge on 2026-12-08; a challenge is never worked around. Next reading on 2026-12-15.

**No adapter exists and none can be written until this changes.** The state is
**indeterminate**, not closed: nothing here says the operator refuses us.

## The measurement, dated

**Six hosts of the same operator**, each with the date it was measured and by
whom — because two independent readings of this same set both said *five* and
they were not the same five:

    tanqeeb.com              2026-09-05   this session      HTTP 202   0 bytes
    algerie.tanqeeb.com      2026-09-05   this session      HTTP 202   0 bytes
    syria.tanqeeb.com        2026-09-05   this session      HTTP 202   0 bytes
    egypt.tanqeeb.com        2026-09-04   issue #155 body   HTTP 202   0 bytes
    yemen.tanqeeb.com        2026-09-04   issue #155 body   HTTP 202   0 bytes
    palestine.tanqeeb.com    2026-09-04   issue #155 comment, 21:15   HTTP 202   0 bytes
    iraq.tanqeeb.com         2026-09-05   another session, relayed    NOT QUERIED HERE

`d41d8cd98f00b204e9800998ecf8427e` is the md5 of the empty string, on all six.

**A seventh host exists and was never queried here.** `iraq.tanqeeb.com` was
found on 2026-09-05 by another session, while it was instructing Iraq, and it
reported the same `202` with an empty body. **This card holds no artefact for
it** — no provenance record, no body, no md5 — so its row says `NOT QUERIED
HERE` rather than repeating a result on someone else's word.

**The counter said `6 of 6` and was internally consistent.** *That is what made
it dangerous: `6 of 6` reads as "everything was looked at", and nothing in the
card contradicted it.* **The list was short, not the count wrong** — and a
short list with a matching total is invisible to every check that compares the
two.

**`countries:` is deliberately NOT extended to `IQ`.** *That line declares
recruitment jurisdictions established by measurement, and nothing about
`iraq.tanqeeb.com` is measured here.* **Declaring a country on a relayed
sighting would put an unmeasured country into every aggregate that groups by
this field.**

**The 2026-09-07 revision is editorial, not a re-measurement** — `verified:`
is left at 2026-09-05 on purpose, and no host was contacted for it.

**The apex is not a country and adds none**; `countries:` carries the five
country subdomains.

> **Why the provenance column is here.** The first version of this sheet listed
> five hosts — four country subdomains and the apex — while the record published
> on 2026-09-04 listed five country subdomains including `palestine`. **Same
> cardinal, different members.** No count signalled it, no sum collapsed, and two
> readers would both have said *five*. It was found by reading the names.
>
> The cause is worth naming: **the issue body listed four, and `palestine` was
> added in a comment.** Reading the body and treating it as the issue is how a
> measurement that exists goes missing.

The guard's own words, which are the finding:

> *HTTP 202 with a 0-byte body — a 2xx that is not 200 is not the document, and
> an empty body states nothing. **This is not an absence**: a 404 would say there
> are no rules, and this says only that something answered.*

**This is a dated observation, not a property of the site.** Nothing in an empty
body distinguishes a deployment from an intermittence, and the same hosts may
answer differently tomorrow.

## It is the operator, not Algeria

`_robots.py` documents `algerie.tanqeeb.com` as the host that answers 202 with
zero bytes, and the shape of the note invites the reader to look for what is
particular about Algeria. **Nothing is.** Four country subdomains answer
identically, **and so does the bare apex `tanqeeb.com`** — which is not a country
at all, so a per-country explanation is ruled out at the operator level.

The Algerian host is the one that produced the fix in #125; it is not the one
that has the behaviour.

## Why the host list stops at six, and why that is not laziness

The issue asks for **every `tanqeeb` subdomain the repository can name**. It can
name one — `algerie.tanqeeb.com` — and this sheet adds the five measured beside
it, four of them from #155 and its comment, one measured here.

**The obvious way to extend the list is to read the apex and let the operator
name its own countries.** That is the method that closed a thirty-two-host
network on 2026-09-05, without composing a single hostname.

**It cannot be used here. The apex is itself indeterminate, and an indeterminate
is not probed** — that is the standing rule, and it binds hardest exactly when
the result would be useful. The alternative, composing `<country>.tanqeeb.com`
for countries the operator plausibly serves, is inventing hostnames.

**So the list is six, it is short for a reason that is written down, and it is
not a claim that the operator serves five markets.**

## Remeasured 2026-12-08 — one host's rules now answer, its content does not

One read each, `bin/fetch-body.py`, declared client (`Claude-User`), on
`palestine.tanqeeb.com` only:

    /robots.txt    2026-12-08 07:54:34Z   HTTP 200   996 bytes   Apache/2.4.71
    /sitemap.xml   between the two       HTTP 202   0 bytes     (not saved; time not printed)
    /              2026-12-08 07:56:55Z   HTTP 202   0 bytes     awselb/2.0

**The rules are readable for the first time.** They refuse everything to a
named list (Amazonbot, meta-externalagent, Baiduspider, SemrushBot and others),
give `ClaudeBot` a `Crawl-delay: 60` with the same path refusals as `*`
(`/search/*?`, `/*?keywords`, `/*?job_id`, `/local-ad/` …), open `/` to `*`, and
declare `Sitemap: https://palestine.tanqeeb.com/sitemap.xml`. `fetch-body.py`
applied the 60 s between its reads.

**The content is not.** The declared sitemap and the root both answer **202
with an empty body**, the root from an AWS load balancer: the same answer as
on 2026-09-05, now behind rules that would otherwise let us in. A silent 202 is
not read as a refusal and is not worked around (bound 2). **Nothing is declared
closed**, and Palestine stays at zero adapters. The other five hosts were not
re-read.

## What this blocks

`syria.tanqeeb.com` is the only known intermediary for the Syrian market. The
country is therefore neither *empty category* nor *access refused* but
**indeterminate**, and the same lock sits on Algeria, Yemen and Egypt.

**Writing "closed" here would be the error the state exists to prevent** —
`robots.txt` was never read, so no refusal was ever expressed. See
`shared/never-fail-silently.md` on the three states, and `shared/robots-policy.md`
for how `None` propagates.

## What would change this

- The hosts answering **200 with a body**, at which point the rules can be read
  and the ordinary guard applies.
- A source outside the operator naming further subdomains — a listing, a press
  page, a link from a site we may read. **Not a guess.**

Until then: **no adapter, no country page claiming a closed market, and no
figure.**
