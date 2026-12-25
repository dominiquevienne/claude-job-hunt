# Board adapter — EthiopiaWork (`www.ethiopiawork.com`, Ethiopia): an AfricaWork node, the English template — shipped as `africatalents.py --host et` over plain HTTP, **122 of the 122 «Job ads found» on 2026-12-08**; the browser route of September is kept as a fallback

<!-- verified: 2026-09-13 -->

<!-- hosts: www.ethiopiawork.com, ethiopiawork.com -->
<!-- script: africatalents.py -->
<!-- countries: ET -->
<!-- terms-read: forbids-automation · https://www.ethiopiawork.com/terms-conditions-use · 2026-12-10 -->
<!-- content: measured · **over plain HTTP, `africatalents.py jobs --host et` read 122 of the 122 «Job ads found» on `/job-vacancies-search-ethiopia`, five pages, 2026-12-08 00:22:18–00:22:58Z, at the host's `Crawl-delay: 10`.** In September: **87 distinct advertisement addresses** over `/job-vacancies-search-ethiopia?page=0…` (25 + 25 + 25 + 12; the next page empty), read from a connected browser tab, **against «87 Job ads found» stated by the page — equal**; the pager is zero-based, as on every AfricaWork host read since `ghanajob.md`; the rules as on the 12th — `ClaudeBot` refused, `*` open, the 2026-09-07 doctrine and #230 · 2026-09-13 -->
<!-- content-2026-12-24: access-refused · **a Cloudflare challenge to our client.** `bin/fetch-body.py` as Claude-User, under the pilote's lift of 08:04:59Z: `https://www.ethiopiawork.com/robots.txt` 200, 2 676 B, md5 27b458791ef0 (08:05:38Z); `https://www.ethiopiawork.com/job-vacancies-search-ethiopia` **403, 5 542 B, md5 3a85334d0388, titled «Just a moment...»** (08:05:49Z). Stopped at that 403; nothing defeated, no tab opened. The list was read over plain HTTP before, so this is a change on the host's side, not a reading fault. `africatalents.py` now names the challenge instead of a count · 2026-12-24 -->
<!-- witness: the page's own «87 Job ads found», read on every page of the walk and printed beside the distinct count («87 emitted, site states 87 — equal») · 2026-09-13 -->
<!-- route: browser · 87 · 2026-09-13 -->
<!-- terms: forbids-automation · the list of what users undertake · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, the list of what users undertake:

> «Not to use bots or alike»

<https://www.ethiopiawork.com/terms-conditions-use>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the same list also says «Do not use the services of the Site for commercial purposes».

Read in a browser tab; the whole text was not kept. The publisher named there is AFRICAWORK HOLDING, LTD. Emploi.cf, read by the
same script, has its own terms and its own sentence (`emploi-cf.md`).

**Off by default.** Until the user writes `boards.ethiopiawork.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `africatalents.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal
stands either way. What follows was measured before the sentence was found (#2273).

**Measured 2026-09-12 at 11:56:29Z UTC for #233, lot 5 — a measurement of the
transport, not a decision about the host.** Every fetch under the declared
identity, the guard on the exact path first, by `bin/fetch-body.py
--allow-refusal` — the four records carry the status, the bytes, the md5 and
the `cf-ray` that answered.

## The rules — reopened by the doctrine of 2026-09-07 and by #230

```
robots.txt      read twice, certain: True, 1836 B, md5 c6370d4bc025 both times — `User-agent: ClaudeBot / Disallow: /`, `*` open
Crawl-delay     **none written** — `www.ethiopiawork.com`, read twice 2026-11-02 (#907), 2 676 B, md5 27b458791ef0 both times; the 1836 B / c6370d4bc025 above is the 2026-09 reading and the vendor file has CHANGED since — the card keeps it, a correction cites what it corrects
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
GET https://www.ethiopiawork.com/                          403, 25 B, md5 9ccabba20b9f    (11:56:29Z)
GET https://www.ethiopiawork.com/                          403, 25 B, md5 9ccabba20b9f    (second fetch)
GET https://www.ethiopiawork.com/search-jobs-ethiopia     403, 25 B, md5 9ccabba20b9f    (11:57:44Z)
GET https://www.ethiopiawork.com/search-jobs-ethiopia     403, 25 B, md5 9ccabba20b9f    (second fetch)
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

## 2026-09-13 10:43 UTC — the browser route, MEASURED (#222): the 403 is for the declared client alone

One Claude-in-Chrome tab, the guard on `/job-vacancies-search-ethiopia` first (`*` open, certain).
**No challenge, no interstitial** — borne 0 held: the 25-byte 403 above goes
to the declared HTTP client and to nobody else.

```
navigate https://www.ethiopiawork.com/job-vacancies-search-ethiopia      200 — «87 Job ads found» · 25 cards a page · pager zero-based (the link labelled «2» is ?page=1)
fetch ?page=0, 1, 2 …  (25 + 25 + 25 + 12)        **87 distinct /job-vacancies-ethiopia/<slug>-<id>** · the next page → 0 cards   10:43 UTC
                                       **87 emitted, site states 87 — equal.**
GET /job-vacancies-ethiopia/logistics-technician-addis-ababa-61632                  200 — a JobPosting in JSON-LD (datePosted 2026-09-11T14:55:01+01:00), the JSON rejected by a strict parser (control characters) — read tolerantly, as `ghanajob.md` says
```

**The procedure is `ghanajob.md`'s six steps with this host's two paths**
— `/job-vacancies-search-ethiopia` for the listing, `/job-vacancies-ethiopia/<slug>-<id>` for the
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
- **Same 1 836-byte managed block and same 25-byte refusal** as the AfricaWork hosts of lots 1–2 — **one read of this host, dated, not a verdict copied from a sibling**: under this very file, lot 2 found five static refusals and two challenges.

## Shipped 2026-12-08 — `africatalents.py --host et` (#1662)

**The node serves the declared client now.** In September it was read in a browser; on 2026-12-08 the rules (the same 5 179-byte file as `www.emploi.cf`: `ClaudeBot` and `Claude-Web` refused by name, `*` open with `Content-Signal: … use=reference` and `Crawl-delay: 10`) and the list answered plain HTTP.

**The English template.** `/job-vacancies-search-ethiopia` states «**122** Job ads found», 25 cards a page by `?page=N`; the facts are «Education level», «Experience level», «Proposed contract», «Region of», «Key Skills». **Two of the 122 addresses carry no `-<id>`** (`/job-vacancies-ethiopia/electrical-engineer-…-addis-ababa`): the first reading called them unreadable (120 of 122); the slug is now their key, and the run read 122 of 122.

Not in the fabricated `*jobsearch.com` network (a different host family, a different template).

