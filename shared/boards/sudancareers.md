# Board measurement — Sudan Careers (`www.sudancareers.com`, Sudan): the challenge of the 11th was not met on the 13th — served to a tab, 28 of 28

<!-- verified: 2026-09-13 -->

<!-- hosts: www.sudancareers.com, sudancareers.com -->
<!-- script: none -->
<!-- countries: SD -->
<!-- terms-read: forbids-automation · https://www.sudancareers.com/terms-conditions-use · 2026-12-13 -->
<!-- terms: forbids-automation · § 3 «Conduct Rules»: bots · 2026-12-13 -->
<!-- content: measured · **28 distinct advertisement addresses** over `/job-vacancies-search-sudan?page=0…` (25 + 3; the next page empty), read from a connected browser tab, **against «28 Job ads found» stated by the page — equal**; the pager is zero-based, as on every AfricaWork host read since `ghanajob.md`; no challenge met by the tab on the 13th where the declared client met one on the 11th; the rules as on the 11th — `ClaudeBot` refused, `*` open, the 2026-09-07 doctrine and #230 · 2026-09-13 -->
<!-- witness: the page's own «28 Job ads found», read on every page and printed beside the distinct count («28 emitted, site states 28 — equal»); the declared client's challenge («Attention Required!», 5 515 B, md5 moving) on `/` on the 11th · 2026-09-13 -->
<!-- route: browser · 28 · 2026-09-13 -->

**Measured 2026-09-11 at 22:10:49Z UTC for #233, lot 1 — a measurement of the
transport, not a decision about the host.** Every fetch under the declared
identity, the guard on the exact path first.

## Refused in writing by the publisher

The publisher refuses automated access in its «Terms & Conditions of Use», § 3 «Conduct Rules»:

> «Not to use bots or alike»

<https://www.sudancareers.com/terms-conditions-use>, read 2026-12-13 in a tab. No sum of money is named.

This is the AfricaWork template: `southsudanjob.md`, `malawijob.md` and the other boards of that network were found refusing
with the same sentence. The same terms grant «the authorization of reproduction […] solely to you in digital form on your
computer for viewing pages seen by your browser».

**Corrected on 2026-12-13.** This card said `no-clause` from 2026-12-13 (#2392): the search for the clause did not look for
the word «bot» alone, and missed this sentence. Read again in a tab the same day.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.sudancareers.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273).

## The rules — reopened by the doctrine of 2026-09-07 and by #230

```
robots.txt      read twice, certain: True — `User-agent: ClaudeBot / Disallow: /`, `*` open
Crawl-delay     **none written** — `www.sudancareers.com`, read twice 2026-11-02 (#907): 200, 2 676 B, md5 27b458791ef0 both times, `crawl_delay` None; the fingerprint recorded above is the 2026-09 reading and the file has **CHANGED** since — the card keeps it, a correction cites what it corrects
identity("/")   http, claude-user      <- the group naming ClaudeBot does not bind Claude-User (owner, 2026-09-07)
verdict()       sweep True, sweep_token claude-user   <- since #230 (2026-09-11)
allowed("/")    True
```

*Before the decision this host was read as closed by name; the decision
reopened it on paper, and this card is the first time its transport was
asked under the permitted token.*

## The transport — a Cloudflare challenge

```
GET https://www.sudancareers.com/     403, 5515 B, md5 0130507effc9    (22:10:49Z)
GET https://www.sudancareers.com/     403, 5515 B, md5 719805e27b1a    (second fetch)
```

**Same size, different md5 on two fetches of the same URL, «Attention
Required! | Cloudflare» — a challenge**, the `revolico` / `mabumbe` family.
*The comparison across hosts is void (the `cf-ray` is in the body); the
comparison of one URL with itself is what says «challenge».* **A challenge is
where the browser branch stops** (borne 2): the plugin neither defeats one nor
asks the user to. Whether a real browser passes it without a person is not
measured, and this card claims nothing either way.

## What this card is, and is not

- **Not a verdict that the host is closed** — the owner's decision, on his
  express validation (rule of 2026-09-08). Recorded: one client, one day, two
  fetches of the root, a challenge.
- **No script, no configuration.** A user with a URL from this host can hand
  it to `cover-letter`; whether that page is served to a browser is not
  established here.

## 2026-09-13 16:55 UTC — the browser route, MEASURED (#222): no challenge to the tab, 28 of 28

```
tab: /                                        200 «Job Vacancies and Recruitment in Sudan | Sudancareers.com» — no interstitial; the home page links /job-vacancies-search-sudan
tab: fetch /job-vacancies-search-sudan?page=0,1,2     25 · 3 · 0  →  **28 distinct data-href addresses**, «28 Job ads found» — **equal**; every address carries its id
```

**The procedure is `ghanajob.md`'s six steps** — guard on the exact listing path first (`*` open, certain), one tab, `fetch('?page=0,1,2…')` 1.5 s apart until a page carries no card, the site's own count read on every page and printed beside the distinct count. The challenge this card recorded on the 11th was for the declared client; the tab was served on its first request. *Whether the challenge is for the client alone or intermittent is not decided by two days; both are recorded.* The smallest AfricaWork inventory read so far — a country at war, 28 advertisements.
