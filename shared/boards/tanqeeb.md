# Board adapter — Tanqeeb (per-country, Arabic-speaking markets): an aggregator; Palestine read in a tab on 2026-12-24, Oman, Algeria, Kuwait, Bahrain and Iraq on 2027-01-01 — off by default, its terms refuse automated collection

<!-- verified: 2027-01-01 -->

<!-- hosts: palestine.tanqeeb.com, oman.tanqeeb.com, algerie.tanqeeb.com, kuwait.tanqeeb.com, bahrain.tanqeeb.com, iraq.tanqeeb.com -->
<!-- script: none -->
<!-- countries: PS OM DZ KW BH IQ -->
<!-- terms-read: forbids-automation · https://palestine.tanqeeb.com/ar/privacy-policy · 2026-12-24 -->
<!-- route: browser · 20495 · 2027-01-01 -->
<!-- counts: PS 1135 (2026-12-24) · OM 6250 · DZ 2528 · KW 6339 · BH 2279 · IQ 1964 · 2027-01-01 -->
<!-- terms: forbids-automation · § 5 «Prohibited Conduct» · 2026-12-24 -->
<!-- content: measured · **2027-01-01 09:42–10:01Z, the pilote's tab (#2937, Q40/Q94/Q75), no challenge shown (the AWS check lifted by itself): `/ar/jobs/search` on five more hosts, each reached from the root's own link, the location filter's «الجميع (N)» — Oman 6 250, Algeria 2 528, Kuwait 6 339, Bahrain 2 279, Iraq 1 964 (19 360) — pager `/ar/jobs/search/page/2`, last page N/20 rounded up on each (313, 127, 317, 114, 99), so 20 cards a page. Our client the same morning: each root 202, 0 B, `x-amzn-waf-action: challenge` (09:36:47–09:41:02Z)** · 2027-01-01 -->
<!-- witness: the location filter's «الجميع» count per host — 1 135 (PS, 2026-12-24) + 19 360 (OM DZ KW BH IQ, 2027-01-01) = 20 495, the route's count · 2027-01-01 -->
<!-- content: measured · **2026-12-24 ~12:3xZ–12:4xZ, the pilote's tab at the owner's request in chat (Q94), no challenge shown: `https://palestine.tanqeeb.com/ar/jobs/search` page 1 — 20 cards (a Telegram promotion in the list is not one), the location filter states «الجميع (١٫١٣٥)» = 1 135, pager «التالي» → `/ar/jobs/search/page/2`. Our client the same day: `/` 202, 0 B (11:54:00Z), the AWS WAF challenge** · 2026-12-24 -->
<!-- witness: the location filter's «الجميع» count, 1 135 on 2026-12-24 — 20 of them read (page 1) · 2026-12-24 -->
<!-- content: indeterminate · **re-measured 2026-12-18 16:50:14 UTC (the 60 s `Crawl-delay` honoured): `https://palestine.tanqeeb.com/` HTTP 202, 0 B, as on 2026-12-08 when the header said `x-amzn-waf-action: challenge`; HTTP only, no tab** · 2026-12-18 -->
<!-- content: indeterminate · all five hosts (palestine, algerie, egypt, syria, yemen) answer their root with HTTP 202, 0 bytes, `server: awselb/2.0` and `x-amzn-waf-action: challenge` — an AWS WAF challenge, never worked around (bound 2); the rules (200) open `/` to `*` · 2026-12-08 -->
<!-- content-2026-12-08-morning: indeterminate · palestine.tanqeeb.com now serves its rules (200), but its sitemap and its root still answer HTTP 202 with a 0-byte body; the other hosts as on 2026-09-05 · 2026-12-08 -->
<!-- witness: bin/fetch-body.py, declared client, one root read per host, 2026-12-08 15:14:41Z–15:18:45Z (Crawl-delay 60 s honoured); provenance kept the header since #1716 -->

## Refused in writing by the publisher

The terms sit in the privacy page, «Terms of Service and Privacy Policy» (Izam, Inc., last updated 2 December 2026;
Egyptian law, the Cairo courts). § 5 «Prohibited Conduct» forbids, without written permission:

> «scrape, harvest or collect data from the Site by automated means»

<https://palestine.tanqeeb.com/ar/privacy-policy>, read 2026-12-24 in the pilote's tab (on 2026-12-10 they were
unreadable: every host answered an AWS challenge to our client).

**The same terms on the five hosts read on 2027-01-01.** Each host's footer links «سياسة الخصوصية» to its own
`/ar/privacy-policy`; the pilote read it there, in the tab, before the first list page: Izam, Inc., «last updated on
December 2, 2026», § 5 «Prohibited Conduct», the same words — Oman 09:43:58Z, Algeria 09:48:39Z, Kuwait 09:52:29Z,
Bahrain 09:56:08Z, Iraq 09:59:40Z. One operator, one text: the refusal binds every instance, and the one line below
covers them all.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.tanqeeb.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab tanqeeb`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
in the user's name. The refusal stands either way (owner, Q46/Q48).

**Tanqeeb is itself an aggregator**: it says it brings jobs from the major recruitment sites. An advert read here may
be another board's; its link is kept as Tanqeeb gives it, and a duplicate of an advert read at its source is the
ledger's to catch (`shared/pipeline-format.md`, #2781).

## The procedure a session follows (Palestine 2026-12-24; Oman, Algeria, Kuwait, Bahrain, Iraq 2027-01-01)

The same template on every host read; `<host>` is one of the six in `hosts:`, never a name composed for another
country.

1. guard `<host>` on `/ar/jobs/search` first. **Only paths without a «?»**: the rules refuse
   `/search/*?`, `/*?keywords`, `/*?countries` and `/*?job_id` to everyone;
2. `navigate https://<host>/ar/jobs/search` in the session's own tab (the root redirects to `/ar`, whose link
   «اطلع على وظائف أخرى في تنقيب» leads there).
   **A check that lifts by itself is waited out and the list read after it (Q75); a check that asks for a click, a
   CAPTCHA or a sign-in: stop, click nothing.** Read the location filter's «الجميع (N)» — **N is the site's count**,
   in Arabic-Indic digits;
3. walk the pager as it writes itself, `/ar/jobs/search/page/P` («التالي»), 1.5 s apart, until a page carries no card;
   collect the distinct `/ar/jobs-in-<segment>/all/jobs/<id>.html` addresses (the id is nine digits). **The key is
   the host and the id, never the segment:** it names the country on five hosts (`jobs-in-palestine`, `-oman`,
   `-kuwait`, `-bahrain`, `-iraq`), but Algeria's cards sit under **`/ar/jobs-in-middle-east/`** (2027-01-01, two
   cards seen), so a filter on the country's own segment would read Algeria as empty;
4. each card: the title as given, the employer («جهة العمل غير مُفصح عنه» when undisclosed: emitted as no employer), the
   field, the place («فلسطين - نابلس», «في الموقع - سلطنة عمان - مسقط»), and the date. **Two date forms:** ordinary
   cards carry a relative one («منذ 23 ساعة», turned into a day from the read time); the card put first, badged
   «تنقيب.كوم / تم التحقق», carries an absolute one («٢٢ نوفمبر ٢٠٢٦», Arabic-Indic digits and an Arabic month
   name) and is read as that day. A badge naming another site («بيت.كوم» Bayt, «فاوند إت الخليج» Foundit Gulf) is
   the card's source; the Telegram promotion in the list is not a card;
5. print **«n emitted, site states N — equal / k short»**, close the tab, then `checked_run.py browser tanqeeb …`.

**Some cards carry a person's or a shop's name as their title, not a job.** The title is emitted as the site gives
it, and nothing more about a person is kept: no poster name beyond the employer field, no profile is opened.

Egypt, Syria and Yemen were not read in a tab and stay as measured below: `countries:` names the six instances
exercised (PS on 2026-12-24; OM, DZ, KW, BH, IQ on 2027-01-01, #2937), and no other.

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

*2027-01-01: `iraq.tanqeeb.com` is now measured here — its rules read by `code` (200, 09:35:12Z), its list read in the
pilote's tab (1 964 stated, 10:00:57Z) — so `IQ` is in `countries:` on that measurement, not on the sighting.*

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
