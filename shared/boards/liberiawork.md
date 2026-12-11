# Board adapter — LiberiaWork (Liberia): the transport refuses the declared client with a 403 — and a connected tab is served the list directly: «72 Job ads found»; `route: browser`

<!-- verified: 2026-12-08 -->

<!-- hosts: www.liberiawork.com, liberiawork.com -->
<!-- script: none -->
<!-- countries: LR -->
<!-- terms-read: forbids-automation · https://www.liberiawork.com/terms-conditions-use · 2026-12-10 -->
<!-- content: measured · **a connected tab, 2026-12-08 13:07:05Z (`/`) and 13:07:31Z (`/job-vacancies-search-liberia`), was served both pages directly — no interstitial**, while the five AfricaWork siblings tried the same minutes (`emploi.ma`, `ghanajob.com`, `namijob.com`, `southsudanjob.com`, `emploiburkina.com`) answered «Un instant…»; the list states **«72 Job ads found»**, 25 adverts on page 1 under `/job-vacancies-liberia/…-<id>`. `Crawl-delay: 10` honoured between the two pages. The declared client got a Cloudflare 403 the same morning (00:19Z, #1664) · 2026-12-08 -->
<!-- witness: the page's own «72 Job ads found», read once in a tab — a statement of the board, not our count · 2026-12-08 -->
<!-- route: browser · 72 · 2026-12-08 -->
<!-- terms: forbids-automation · § 3 «Conduct Rules» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, § 3 «Conduct Rules»:

> «Not to use bots or alike»

<https://www.liberiawork.com/terms-conditions-use>, read 2026-12-10.

Scope: the sentence is in the rules a registered candidate accepts; the text does not say whether it binds a reader without an account, so it is read strictly.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.liberiawork.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab liberiawork`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
as before, in the user's name. The refusal stands either way. What follows was measured before the sentence was found (#2273).

## What was measured

<!-- content-2026-09-13: measured · **48 distinct advertisement addresses** over `/job-vacancies-search-liberia?page=0…` (25 + 23; the next page empty), read from a connected browser tab, **against «48 Job ads found» stated by the page — equal**; the pager is zero-based, as on every AfricaWork host read since `ghanajob.md`; the rules as on the 12th — `ClaudeBot` refused, `*` open, the 2026-09-07 doctrine and #230 · 2026-09-13 -->
<!-- witness-2026-09-13: the page's own «48 Job ads found», read on every page of the walk and printed beside the distinct count («48 emitted, site states 48 — equal») · 2026-09-13 -->
<!-- route-2026-09-13: browser · 48 · 2026-09-13 -->

**Measured 2026-09-12 at 12:22:49Z UTC for #233, lot 6 — a measurement of the
transport, not a decision about the host.** Every fetch under the declared
identity, the guard on the exact path first, by `bin/fetch-body.py
--allow-refusal` — the four records carry the status, the bytes, the md5 and
the `cf-ray` that answered.

## The rules — reopened by the doctrine of 2026-09-07 and by #230

```
robots.txt      read twice, certain: True, 1836 B, md5 c6370d4bc025 both times — `User-agent: ClaudeBot / Disallow: /`, `*` open
Crawl-delay     **none written** — `www.liberiawork.com`, read twice 2026-11-02 (#907), 2 676 B, md5 27b458791ef0 both times; the 1836 B / c6370d4bc025 above is the 2026-09 reading and the vendor file has CHANGED since — the card keeps it, a correction cites what it corrects
identity("/")   http, claude-user      <- the group naming ClaudeBot does not bind Claude-User (owner, 2026-09-07)
verdict()       sweep True, sweep_token claude-user   <- since #230 (2026-09-11)
allowed("/")    True
```

*The file is Cloudflare's managed content block, byte for byte — the
`Content-Signal` preamble and nine named crawlers refused, `ClaudeBot` among
them — with not one line of the operator's own.* Before the decision this
host was read as closed by name; the decision reopened it on paper, and this
card is the first time its transport was asked under the permitted token.

## The transport — a static 403, the provider default

```
GET https://www.liberiawork.com/                         403, 25 B, md5 9ccabba20b9f    (12:22:49Z)
GET https://www.liberiawork.com/                         403, 25 B, md5 9ccabba20b9f    (second fetch)
GET https://www.liberiawork.com/search-jobs-liberia     403, 25 B, md5 9ccabba20b9f    (12:24:56Z)
GET https://www.liberiawork.com/search-jobs-liberia     403, 25 B, md5 9ccabba20b9f    (second fetch)
```

**Same size, same md5 on four fetches, root and listing alike — a static
body, and it is the 25-byte default served by the same provider on unrelated
hosts** (`www.jobstore.com`, `www.hays.fr`, `kariera.mk`, `www.tala-com.com`,
`sptojobslink.com`, and the five of lot 1: the same bytes,
`9ccabba20b9f4ec7d18bd6644579e5bf`). *A body shared between unrelated
hosts is a provider default, not a page anyone wrote for this host.* **The
rules permit and the transport refuses the client: family (1) of #222 — the
case where a browser is legitimate** (#66: it changes the layer, not the
permission). Not measured here: this session has no browser instrument; an
OPEN under a real browser would make this host a candidate for a browser
adapter, and that is the pilot's to assign.

## 2026-09-13 10:44 UTC — the browser route, MEASURED (#222): the 403 is for the declared client alone

One Claude-in-Chrome tab, the guard on `/job-vacancies-search-liberia` first (`*` open, certain).
**No challenge, no interstitial** — borne 0 held: the 25-byte 403 above goes
to the declared HTTP client and to nobody else.

```
navigate https://www.liberiawork.com/job-vacancies-search-liberia      200 — «48 Job ads found» · 25 cards a page · pager zero-based (the link labelled «2» is ?page=1)
fetch ?page=0, 1, 2 …  (25 + 23)        **48 distinct /job-vacancies-liberia/<slug>-<id>** · the next page → 0 cards   10:44 UTC
                                       **48 emitted, site states 48 — equal.**
GET /job-vacancies-liberia/sales-manager-executive-monorovia-71615                  200 — a JobPosting in JSON-LD (datePosted 2026-09-11T13:55:01+00:00), the JSON rejected by a strict parser (control characters) — read tolerantly, as `ghanajob.md` says
```

**The procedure is `ghanajob.md`'s six steps with this host's two paths**
— `/job-vacancies-search-liberia` for the listing, `/job-vacancies-liberia/<slug>-<id>` for the
advertisement (the id is the trailing number): guard → tab → `?page=0, 1,
2 …` until empty, 1.5 s apart → **«n emitted, site states N»** → the
JobPosting read tolerantly → close.

## What this card is, and is not

- **Not a verdict that the host is closed** — the owner's decision, on his
  express validation (rule of 2026-09-08). Recorded: one client, one day, two
  fetches each of the root and a listing path, a static refusal.
- **No script, no configuration.** A user with a URL from this host can hand
  it to `cover-letter`; whether that page is served to a browser is not
  established here.
- **AfricaWork franchise** (the same 1 836-byte managed block as `www.emploibenin.com`, `www.emploi.cm`) and the static default — **one read of this host, dated**: under this very file two lot-2 members answer a challenge instead.

## Tab measurement, 2026-12-08

Lot du pilote du 08.12 (cd), règle d'`ab` : un onglet connecté, `navigate` seul, sans rechargement, interstitiel, widget ni case cochée — page servie = borne 0 et la route navigateur compte ; « Un instant… » / Turnstile = borne 2, onglet abandonné. Garde prise sur l'URL exacte (`allowed()` True) dans un appel distinct, avant l'onglet. `/` and `/job-vacancies-search-liberia` were served without a challenge (13:07:05Z, 13:07:31Z): **72 Job ads found** (48 on 2026-09-13), 25 a page. The five AfricaWork siblings tried in the same minutes were all challenged (#1660, #1661, #1663, #1665, #1666): LiberiaWork is the only node of this batch that a tab is served.
