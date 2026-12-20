# Board measurement — Jobs Antigua and Barbuda (`jobsantigua.ag`, Antigua and Barbuda): «current government vacancies refreshed regularly» by its search snippet — Cloudflare answers 522 (origin unreachable) to the declared client twice and to curl on 2026-09-18, ~80 s each; nothing of the site was read; indeterminate, a measure to redo; no adapter yet

<!-- verified: 2026-12-20 -->

<!-- hosts: jobsantigua.ag -->
<!-- script: none -->
<!-- countries: AG -->
<!-- terms-read: unreadable · https://jobsantigua.ag/terms/ · 2026-12-19 -->
<!-- content: measured · **`https://jobsantigua.ag/robots.txt` 200 (475 B, md5 `aeb5c8f79154…`), 2026-12-20 11:52Z, read the same minute on the six «Jobs <country>» hosts: the `*` group refuses `/jobs/`, `/job/` and `/employer/` in writing** (`allowed()` False, certain, on `/jobs/`, `/jobs/page/2/`, `/job/<slug>/` and `/employer/`; `/` and `/terms/` open) — the listing route the control of 2026-10-27 left to be established is closed by the rules on every route, as on `jobsnassaubahamas.com` since 2026-11-10. The 522 of September is over. The owner's closure below stands; its reason is now a written refusal, no longer a mute host · 2026-12-20 -->
<!-- content: indeterminate · **the root answers 522 on two reads by the declared client (07:31:20→07:32:42 and →07:34:05 UTC; 16 B `error code: 522`, md5 2c2dae9e9cdd), the same 522 to curl — Cloudflare could not reach the origin; nothing read, rules not read (`_robots.allowed` → open, `certain: False`); the search engine's snippet is the only text known — reported, not measured** — **second control 2026-09-21, 06:22:02 and 06:23:24 UTC: the same 522 twice — 16 B `error code: 522`, md5 2c2dae9e9cdd, the bytes of 2026-09-18; the origin is still unreachable behind Cloudflare, nothing read** — **2026-12-19 10:33:34Z (code-europe):** the rules are read (200, 475 B, md5 aeb5c8f7…, no `Sitemap:`), and `User-agent: *` refuses `/job/`, `/jobs/`, `/job-tag/` and `/employer/` — `allowed()` False, certain; borne 1, so the list was not read by any route, and `override_robots` is the user's to set (13.09). Content stays indeterminate; nothing is declared closed. · 2026-09-21 -->
<!-- witness: partial — CONTROL OF 2026-10-27 17:39–17:47 UTC on `jobsantigua.ag`, and the « un hôte muet » half of the `route:` line below is PÉRIMÉE on the object: the root now SERVES. Two reads by the declared client (`Claude-User`, claude-job-hunt/1.256.0), the guard taken on the exact URL in a turn of its own: **200 — 92174 B at 17:44:04Z** and **200 — 92174 B at 17:46:53Z** — against **16 B of Cloudflare `error code: 522`, nothing read, on 2026-09-18 AND again on 2026-09-21**. The rules file is now READ with a 200 (`state: read`, `certain: True`) where a 522 is served on every path, `robots.txt` included. **RATE, because an absent `Crawl-delay` is NOT an absence of a rate limit — only a threshold nobody stated, and ~9 requests in 2 min 30 once raised an antirobot interstitial on a host that writes no delay:** this host writes NO `Crawl-delay` (`crawl_delay_s: null` in the provenance of both reads, and none rendered by the guard), so the cadence is OURS and it is recorded here — **3 requests in this control, one for `robots.txt` in the guard turn at 17:39–17:41 UTC then the root at 17:44:04Z and at 17:46:53Z, 2 min 49 s apart** — and nothing beyond the root was walked. **The `md5` MOVES between the two reads (0aaff5af1ef3 → ed3c43c497f4), so the body carries a per-request element and the SIZE is the stable witness here, never the fingerprint** — and no cross-host md5 comparison is valid for this family. NATURE, because a byte count names a SIZE and never a nature: WordPress 7.1.3 on the `superio` theme with `wp-job-board-pro`, i.e. a job board BY CONSTRUCTION (« Login as Candidate/Employer », « Post Jobs », « Find Jobs »), and the five hosts of this family carry the IDENTICAL set of eight plugins; but the ROOT serves an editorial guide with **0 `JobPosting` and 0 `ld+json` block**, so this verdict describes the ROOT and NOT the ad pages — the listing route is still TO BE ESTABLISHED and was deliberately not swept. **THE CLASSIFICATION DOES NOT MOVE, AND THAT IS BY DESIGN:** `classify()` reads `route_none_of()` FIRST and returns `infaisable` at once, and its own source says of `witness:` « which this function never reads » — so this line is a DETECTOR, not a reclassification, and nothing downstream (the page counter, `data-nonfaisable`, the ratio, the Atlas aggregate) can show it. **Do not « fix » `classify()` on the strength of this contradiction: it is sound.** Lifting a closure is the OWNER's decision (§2 sexies); measured under #1142 point 4 and carried there · 2026-10-27 -->
<!-- witness: none — nothing was read · 2026-09-18 -->
<!-- route: none · non faisable — décision du propriétaire du 18.09.2026 (un hôte muet reçoit un ticket adapter+blocked qui dit pourquoi et ce qui lèverait), #749 · 2026-09-19 -->

**Found by the Antigua and Barbuda search of #620 (a country never
searched), measured 2026-09-18 07:29–07:34 UTC by the declared client, the guard
on the exact path first, `bin/fetch-body.py`, two reads.** The method is
written on #620: four searches naming the Government, the Labour
Department's One Stop Employment Centre and the private boards, no composed
host names. *A measurement, not an adapter.*

```
_robots.allowed('jobsantigua.ag', '/')   open, certain False (the rules file did not answer)
GET https://jobsantigua.ag/   522 ×2 (client, ~80 s each), 522 (curl) — «error code: 522», Cloudflare's origin timeout
```

**An origin down is neither a refusal nor a permission** — the fourth «Jobs <country>» island host with the same 16 bytes today (`jobsstlucia.lc`, `jobsseychelles.sc`, and `jobsnassaubahamas.com` on 2026-09-16): one operator's family, one origin down, by the shape of it — observed, not concluded. Not «closed»: the next control is 2026-09-21 (a deferred task of the session that measured).

## The control three days on — the same 522 twice

```
GET https://jobsantigua.ag/   522 ×2 by the declared client (06:22:02 and 06:23:24 UTC) — 16 B «error code: 522», md5 2c2dae9e9cdd, identical to 2026-09-18
```

**Three days later the origin is still unreachable, and the six island hosts
on these 16 bytes answer the same today** (jobsstlucia.lc, jobsseychelles.sc,
jobsantigua.ag, jobsstvincent.com, jobsindominica.com; jobsnassaubahamas.com
was not in this control). Nothing read, still not «closed»: #749 stays
`blocked` with this date; next control 2026-09-28.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: the home page links «Terms and Conditions and Privacy Policy» at `/terms/`, which answered HTTP 404 with no body. Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

One attempt by `code-europe`, `hote-libre` first, never asked again. **The host answers again** (in September a Cloudflare 522, an origin down): the root answered 200 (92 635 B, 09:44:07Z) and its footer links «Terms and Conditions and Privacy Policy» → `/terms/`, which answered **404 with 0 bytes**. The terms are linked and did not answer. Not read is not forbidden, and nothing is declared closed.

## The rules refuse the list to everyone

The host answers again (the 522 of September is over). On 2026-12-19 at 10:33:34Z the rules file was read: HTTP 200, 475 B, md5 aeb5c8f791543c4ec29908f96fd9e8b0, **no `Sitemap:` line**, and the `User-agent: *` group writes `Disallow: /job/`, `/job-tag/`, `/jobs/`, `/employer/`, `/employers/` and the `/candidate…/` paths. `allowed()` answers False, certain, on `/jobs/` and `/job/<slug>/` for our token as for everyone. That is borne 1: the list is closed to every route, the browser included, unless the user sets `override_robots` in their own name (decision of 13.09). `/` is permitted and carries no advert; `/feed/`, `/wp-sitemap.xml` and `/wp-json/` are not refused by the letter but would serve the same resource, so they are refused by intention and were NOT retrieved. Content stays indeterminate, no adapter is proposed, and nothing is declared closed.

**A shared operator is probable — an observation, not a conclusion:** on 2026-12-19 the same 475-byte `robots.txt` (md5 aeb5c8f791543c4ec29908f96fd9e8b0) is served byte for byte by five hosts (jobsantigua.ag, jobsindominica.com, jobsseychelles.sc, jobsstlucia.lc, jobsnassaubahamas.com), and the six «Jobs <country>» hosts, jobsstvincent.com included, serve the same WordPress theme («superio», a login box and long SEO prose, no advert on the home page). They are not in the africajobsearch network of 32. Whether the adverts behind `/job/` are dated and the employers real is NOT measurable: the only page that would say it is refused.
