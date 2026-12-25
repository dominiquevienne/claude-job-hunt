# Board adapter — «מכרזיה דרושים» (`jobs.michraziya.co.il`, Israel), public- and social-sector vacancies aggregated daily: **`michraziya.py` reads page 1 of each of the 12 field pages, the newest only** — off by default, its terms forbid automated collection

<!-- verified: 2026-12-23 -->

<!-- hosts: jobs.michraziya.co.il -->
<!-- script: michraziya.py -->
<!-- countries: IL -->
<!-- terms-read: forbids-automation · https://jobs.michraziya.co.il/terms?view=jobs · 2026-12-23 -->
<!-- terms: forbids-automation · § 6 · 2026-12-23 -->
<!-- content: measured · **by `bin/fetch-body.py`, not by the script**: the root (15:21:50Z) states «5,112 משרות פתוחות» from 644 bodies, and `/sitemap-posts.xml` (15:25:05Z) lists 5 112 posts; `/field/it` (15:25:22Z) states 139 with 20 cards on page 1, which `michraziya.py`'s parser reads 20 of 20; `/field/it?page=2` (15:25:27Z) and `/?page=2` (15:25:20Z) answer 403. No live run of the script was made: a single reading of an off-by-default adapter is made by fetch-body only until the owner says otherwise (the pilot's order of 23.12) · 2026-12-23 -->
<!-- witness: each field page's «N פתוחות כעת» — 139 for `it` · 2026-12-23 -->

**Found by the IL coverage pass of 23.12** (issue #2808) through a web search result. The board is operated by YatedLabs. It gathers vacancies every day from the public employers' own publications: ministries, local authorities, hospitals, academia, non-profits. Each vacancy links to the employer's official notice. It overlaps the Civil Service Commission's own site (#2807) for the ministries.

## Refused in writing by the publisher

The terms of use («תנאי שימוש», updated June 2026), linked from every page's footer, § 6:

> «השימוש בלוח מותר לחיפוש עבודה ולצרכיו האישיים של המשתמש. אסור: לבצע איסוף אוטומטי (scraping), העתקה שיטתית או הורדה המונית של תוכן; למכור, להפיץ או להעניק גישה לצד שלישי; לפגוע בתקינות הלוח או לעקוף אמצעי אבטחה.»

In English: use of the board is allowed for job seeking and the user's personal needs. Forbidden: automated collection (scraping), systematic copying or mass download of content; selling, distributing or giving access to a third party; harming the board or bypassing security measures.

<https://jobs.michraziya.co.il/terms?view=jobs>, read 2026-12-23 in a real tab: our client got 403 there, and a Cloudflare check lifted by itself without a click (Q75). No penalty is stated and no clause names AI. No directive of `robots.txt` repeats it, so `allowed()` cannot see it.

Scope: § 7 forbids commercial use of the board's content without written permission

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.michraziya.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `michraziya.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the board as not read, with the clause.

## Rules

`jobs.michraziya.co.il/robots.txt` (15:21Z): `User-agent: *` allows `/`, refuses `/_e` and `/?` (with `Allow: /?page=`), and declares a sitemap.

## Why page 1 only — a permanent bound

- **Every address with a query string is refused to our client** (403 Cloudflare): the pager of every list (`?page=N`) and the terms page, although the rules allow `/?page=`. The script never asks one. That refusal is served to us, and we do not route around it.
- **No post page is ever asked.** The sitemap lists every post (5 112), but reading them one by one is the «הורדה המונית» (mass download) § 6 forbids by name.
- **What is left** are the 12 field pages (`/field/<slug>`, the site's own links on `/browse`), page 1 each: 20 vacancies, newest first. That is about 240 of the root's ~5 100.
- **The run says so every time and exits 0:** it is a window on the newest, never a list held against a count (the pilot's ruling of 23.12).

## The adapter

```
python3 skills/job-scan/scripts/michraziya.py list [--field it ...] [--limit N]
```

- **Fields:** `admin`, `education`, `welfare`, `health`, `operations`, `finance`, `engineering`, `culture`, `enforcement`, `management`, `it`, `legal`. Default: all twelve; a vacancy listed in two fields is read once.
- **The record:**
  - id and address (never opened), title;
  - the publishing body, city, unit;
  - deadline (day), who may apply, scope, field.
  - The summary is not kept.
- **Exits:**
  - 2: an HTTP error, no «N פתוחות כעת» (a changed page or a challenge), or no card while N > 0.
  - 6: a card without its address or title.
  - 7: the board is off, a rule refuses, an unknown field, or an address that is not a field page.
  - 8: unreadable rules.
