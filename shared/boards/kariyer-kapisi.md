# Board measurement — Kariyer Kapısı, kamu işe alım (`kariyerkapisi.gov.tr`, Turkey): the Presidency's public-recruitment portal — **the list page is served, 0 notices in its HTML**

<!-- verified: 2026-12-13 -->

<!-- hosts: kariyerkapisi.gov.tr -->
<!-- script: none -->
<!-- countries: TR -->
<!-- terms-read: none-found · https://kariyerkapisi.gov.tr/ · 2026-12-10 -->
<!-- content: indeterminate · **`/isealim` (200, 18 791 B, 07:19:45 UTC) carries 0 notices in its HTML: the list is filled by script. `/RSS/RssLinkiAl` is a form that builds feed addresses, not a feed** · 2026-12-10 -->
<!-- witness: none — no notice was read · 2026-12-10 -->

**No terms of use found**, 2026-12-10 at 18:54Z: The page is drawn in a tab with no link at all.

**What it is:** The Turkish State's recruitment portal (Human Resources Office of the Presidency).

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- **An RSS builder exists.** What it produces was not asked: no address was composed.
- The next measure is one real tab, without a sign-in; applications go through e-Devlet, never opened.

## The tab, after the HTTP read

`/isealim` displays without a sign-in or a challenge, and its table stays **empty** 8 s after loading (08:13 UTC): the heading
«Aktif İlanlar», no row. Whether there was no notice that day or a filter must be chosen first is not established. No route.

## 2026-12-13: the request that carries the list (#2128)

**Read by `code` in a real tab, 19:17Z, navigation only.** `kariyerkapisi.gov.tr/robots.txt` answers 404, so there are certainly no rules (19:16:53Z).

- `/isealim` displays without a challenge. «e-Devlet ile Giriş» is a link in the header, not a sign-in wall.
- **The list is loaded by script from `api.kariyerkapisi.gov.tr`, path `/api/ilan/GetIseAlimPage`.** Its CORS preflight (`OPTIONS`) was still pending 11 s after loading (19:17:33Z), and the table stayed empty, as on 2026-12-10.
- Host and path are recorded; nothing was replayed. Whether the API is public and keyless is not established, because it never answered the tab.

**Still no route, and why:** in two tabs on two days, the page's own list request never completed. It is not a refusal and not a challenge. The host is not declared closed.

**Ticket:** #2128 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
