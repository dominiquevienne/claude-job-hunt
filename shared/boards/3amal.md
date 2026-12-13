# Board adapter — 3amal (Egypt): reopened by the 2026-09-07 doctrine, and the transport answers a challenge — and served to a browser

<!-- verified: 2026-09-13 -->

<!-- hosts: www.3amal.com, 3amal.com -->
<!-- script: none -->
<!-- countries: EG -->
<!-- terms-read: forbids-automation · https://www.3amal.com/terms-conditions-use · 2026-12-13 -->
<!-- terms: forbids-automation · § 3 «Conduct Rules»: bots · 2026-12-13 -->
<!-- content: measured · **49 distinct advertisement addresses** over `/job-vacancies-search-egypt?page=0…` (25 + 24; the next page empty), read from a connected browser tab, **against «49 Job ads found» stated by the page — equal**; the pager is zero-based, as on every AfricaWork host read since `ghanajob.md`; the rules as on the 12th — `ClaudeBot` refused, `*` open, the 2026-09-07 doctrine and #230 · 2026-09-13 -->
<!-- witness: the page's own «49 Job ads found», read on every page and printed beside the distinct count («49 emitted, site states 49 — equal») · 2026-09-13 -->
<!-- route: browser · 49 · 2026-09-13 -->

**Measured 2026-09-12 at 11:00:40Z UTC for #233, lot 3 — a measurement of the
transport, not a decision about the host.** Every fetch under the declared
identity, the guard on the exact path first, by `bin/fetch-body.py
--allow-refusal` — the four records carry the status, the bytes, the md5 and
the `cf-ray` that answered.

## Refused in writing by the publisher

The publisher refuses automated access in its «Terms & Conditions of Use», § 3 «Conduct Rules»:

> «Not to use bots or alike»

<https://www.3amal.com/terms-conditions-use>, read 2026-12-13 by `bin/fetch-body.py`. No sum of money is named.

This is the AfricaWork template: `southsudanjob.md`, `malawijob.md` and the other boards of that network were found refusing
with the same sentence. The same terms grant «the authorization of reproduction […] solely to you in digital form on your
computer for viewing pages seen by your browser».

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.3amal.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273).

## The rules — reopened by the doctrine of 2026-09-07 and by #230

```
robots.txt      read twice, certain: True, 1836 B, md5 c6370d4bc025 both times — `User-agent: ClaudeBot / Disallow: /`, `*` open
Crawl-delay     **none written** — `www.3amal.com`, read twice 2026-11-02 (#907), 2 676 B, md5 27b458791ef0 both times; the 1836 B / c6370d4bc025 above is the 2026-09 reading and the vendor file has CHANGED since — the card keeps it, a correction cites what it corrects
identity("/")   http, claude-user      <- the group naming ClaudeBot does not bind Claude-User (owner, 2026-09-07)
verdict()       sweep True, sweep_token claude-user   <- since #230 (2026-09-11)
allowed("/")    True
```

*The file is Cloudflare's managed content block, byte for byte — the
`Content-Signal` preamble and nine named crawlers refused, `ClaudeBot` among
them — with not one line of the operator's own.* Before the decision this
host was read as closed by name; the decision reopened it on paper, and this
card is the first time its transport was asked under the permitted token.

## The transport — a Cloudflare challenge

```
GET https://www.3amal.com/                       403, 5508 B, md5 432742a1d766    (11:00:40Z)
GET https://www.3amal.com/                       403, 5508 B, md5 766bcdd19c91    (second fetch)
GET https://www.3amal.com/search-jobs-egypt     403, 5508 B, md5 7c8ac4b7a7b0    (11:02:11Z)
GET https://www.3amal.com/search-jobs-egypt     403, 5508 B, md5 7b951ecbf13c    (second fetch)
```

**Same size, different md5 on two fetches of the same URL, «Attention
Required! | Cloudflare» — a challenge**, the `revolico` / `mabumbe` /
`sudancareers` family. *Masking the 16-hex `cf-ray` in the two bodies leaves
one difference, a base64 timestamp in `__CF$cv$params` — the whole of the
movement is the edge's own stamp.* *The comparison across hosts is void (the
`cf-ray` is in the body); the comparison of one URL with itself is what says
«challenge».* **A challenge is where the browser branch stops** (borne 2): the
plugin neither defeats one nor asks the user to. Whether a real browser passes
it without a person is not measured, and this card claims nothing either way.

## 2026-09-13 10:54 UTC — the browser route, MEASURED (#222): the 403 is for the declared client alone

One Claude-in-Chrome tab, the guard on `/job-vacancies-search-egypt` first (`*` open, certain).
**No challenge** — borne 0 held.

```
navigate https://www.3amal.com/job-vacancies-search-egypt      200 — «49 Job ads found» · 25 cards a page · pager zero-based
fetch ?page=0, 1, 2 …  (25 + 24)        **49 distinct /job-vacancies-egypt/<slug>-<id>** · the next page → 0     10:54 UTC
                                       **49 emitted, site states 49 — equal.**
```

**The procedure is `ghanajob.md`'s six steps with this host's two paths**
(`/job-vacancies-search-egypt`, `/job-vacancies-egypt/<slug>-<id>`); the advertisement page carries a
JobPosting behind malformed JSON on every AfricaWork host read so far and
is read tolerantly.

## What this card is, and is not

- **Not a verdict that the host is closed** — the owner's decision, on his
  express validation (rule of 2026-09-08). Recorded: one client, one day, two
  fetches each of the root and a listing path, a challenge.
- **No script, no configuration.** A user with a URL from this host can hand
  it to `cover-letter`; whether that page is served to a browser is not
  established here.
- **AfricaWork franchise** (#233, corrected table): the same 1 836-byte managed block as `www.emploibenin.com`, `www.emploi.cm`, `www.emploisenegal.com` — and the challenge answer, not the static default, as `www.emploi.cd` and `www.emploiguinee.com` in lot 2: **one rules file, two transports, so each host is read for itself.**
