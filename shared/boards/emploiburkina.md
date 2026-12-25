# Board adapter — Emploi Burkina (Burkina Faso): reopened by the 2026-09-07 doctrine, and the transport refuses the client with a static 403 — and served to a browser

<!-- verified: 2026-09-13 -->

<!-- hosts: www.emploiburkina.com, emploiburkina.com -->
<!-- script: none -->
<!-- countries: BF -->
<!-- terms-read: forbids-automation · https://www.emploiburkina.com/conditions-generales-utilisation · 2026-12-10 -->
<!-- content: measured · **73 distinct advertisement addresses** over `/recherche-jobs-burkina-faso?page=0…` (25 + 25 + 23; the next page empty), read from a connected browser tab, **against «73 Offres d'emploi trouvées» stated by the page — equal**; the pager is zero-based, as on every AfricaWork host read since `ghanajob.md`; the rules as on the 12th — `ClaudeBot` refused, `*` open, the 2026-09-07 doctrine and #230 · 2026-09-13 -->
<!-- witness: the page's own «73 Offres d'emploi trouvées», read on every page of the walk and printed beside the distinct count («73 emitted, site states 73 — equal») · 2026-09-13 -->
<!-- route: browser · 93 · 2026-12-24 -->
<!-- route-before-2026-12-24: browser · 73 · 2026-09-13 -->
<!-- terms: forbids-automation · «Code de bonne conduite» · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, «Code de bonne conduite»:

> «ne pas recourir à l’utilisation de logiciels robot ou similaires»

In English: not to resort to robot software or the like.

<https://www.emploiburkina.com/conditions-generales-utilisation>, read 2026-12-10.

Scope: the sentence is in the rules a registered candidate accepts; the text does not say whether it binds a reader without an account, so it is read strictly.

**Off by default.** This board is read in a browser tab, and a tab that Claude drives is automation too. Until the user
writes `boards.emploiburkina.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `checked_run.py tab emploiburkina`
answers «off»: no tab is opened on it, and the scan report names it as not read, with the clause. With the line it is read
as before, in the user's name. The refusal stands either way. What follows was measured before the sentence was found (#2273).

## What was measured

**Measured 2026-09-12 at 11:18:58Z UTC for #233, lot 4 — a measurement of the
transport, not a decision about the host.** Every fetch under the declared
identity, the guard on the exact path first, by `bin/fetch-body.py
--allow-refusal` — the four records carry the status, the bytes, the md5 and
the `cf-ray` that answered.

## The rules — reopened by the doctrine of 2026-09-07 and by #230

```
robots.txt      read twice, certain: True, 1836 B, md5 c6370d4bc025 both times — `User-agent: ClaudeBot / Disallow: /`, `*` open
Crawl-delay     **none written** — `www.emploiburkina.com`, read twice 2026-11-02 (#907), 2 676 B, md5 27b458791ef0 both times; the 1836 B / c6370d4bc025 above is the 2026-09 reading and the vendor file has CHANGED since — the card keeps it, a correction cites what it corrects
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
GET https://www.emploiburkina.com/                                 403, 25 B, md5 9ccabba20b9f    (11:18:58Z)
GET https://www.emploiburkina.com/                                 403, 25 B, md5 9ccabba20b9f    (second fetch)
GET https://www.emploiburkina.com/recherche-jobs-burkina-faso     403, 25 B, md5 9ccabba20b9f    (11:21:12Z)
GET https://www.emploiburkina.com/recherche-jobs-burkina-faso     403, 25 B, md5 9ccabba20b9f    (second fetch)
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

## 2026-09-13 10:41 UTC — the browser route, MEASURED (#222): the 403 is for the declared client alone

One Claude-in-Chrome tab, the guard on `/recherche-jobs-burkina-faso` first (`*` open, certain).
**No challenge, no interstitial** — borne 0 held: the 25-byte 403 above goes
to the declared HTTP client and to nobody else.

```
navigate https://www.emploiburkina.com/recherche-jobs-burkina-faso      200 — «73 Offres d'emploi trouvées» · 25 cards a page · pager zero-based (the link labelled «2» is ?page=1)
fetch ?page=0, 1, 2 …  (25 + 25 + 23)        **73 distinct /offre-emploi-burkina-faso/<slug>-<id>** · the next page → 0 cards   10:41 UTC
                                       **73 emitted, site states 73 — equal.**
GET /offre-emploi-burkina-faso/commercial-ouagadougou-321012                  200 — a JobPosting in JSON-LD (datePosted 2026-09-11T16:10:43+01:00), the JSON rejected by a strict parser (control characters) — read tolerantly, as `ghanajob.md` says
```

**The procedure is `ghanajob.md`'s six steps with this host's two paths**
— `/recherche-jobs-burkina-faso` for the listing, `/offre-emploi-burkina-faso/<slug>-<id>` for the
advertisement (the id is the trailing number): guard → tab → `?page=0, 1,
2 …` until empty, 1.5 s apart → **«n emitted, site states N»** → the
JobPosting read tolerantly → close.

## 2026-12-24 — read again in a tab, at the owner's request (Q94)

The pilote's tab, opened at the owner's own request in chat, before 11:06Z: `https://www.emploiburkina.com/recherche-jobs-burkina-faso` → **«93 Offres d'emploi trouvées»**, the same cards as in September (title link, employer in capitals, excerpt, the labelled facts, a `DD.MM.YYYY` date), the pager zero-based. After the 6 s wait no check was on screen; one that lifts by itself may have passed before the look, which is not established. One card links an employer page. Nothing was clicked. No script ships, and this session ran no tab (its own tab was refused by the classifier on 2026-12-24; the pilote's was not).

**A check that lifts by itself is waited out (owner, Q75, 2026-12-21; Q94, 2026-12-24).** If the tab first shows Cloudflare's «Vérification de sécurité en cours» / «Un instant…» and then «Vérification réussie» **with no click**, wait for the list (about 6 s on 2026-12-24) and read after it. A check that asks for a click, a CAPTCHA or a sign-in: stop, click nothing, and say so. A `Disallow` read on the path closes every route.

## What this card is, and is not

- **Not a verdict that the host is closed** — the owner's decision, on his
  express validation (rule of 2026-09-08). Recorded: one client, one day, two
  fetches each of the root and a listing path, a static refusal.
- **No script, no configuration.** A user with a URL from this host can hand
  it to `cover-letter`; whether that page is served to a browser is not
  established here.
- **AfricaWork franchise** (the same 1 836-byte managed block as `www.emploibenin.com`, `www.emploi.cm`, `www.emploisenegal.com`) and the static default, as five of seven in lot 2 — **one read of this host, dated**: under this very file two lot-2 members answer a challenge instead.
