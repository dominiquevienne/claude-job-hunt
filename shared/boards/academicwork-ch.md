# Board adapter — Academic Work Switzerland (`www.academicwork.ch`, Switzerland): the Nordic staffing and recruitment network's Swiss front — `academicwork.py --host ch`, **the same stack as Norway and Sweden under its own tenant, with two advert paths (French and German); the consultant (`owningCm`) never emitted**

<!-- verified: 2026-12-29 -->

<!-- hosts: www.academicwork.ch -->
<!-- script: academicwork.py -->
<!-- countries: CH -->
<!-- terms-read: no-clause · https://www.academicwork.ch/qui-sommes-nous/conditions-dutilisation · 2026-12-29 -->
<!-- route: http -->
<!-- content: measured · **`academicwork.py list --host ch` on 2026-12-29 08:33:52–08:35:31 UTC: 48 emitted, the site states 48 on `/offres-emploi` (`totalItems` 48, «48 Résultats») — equal; 48 job rows in the sitemap (39 `/offres-emploi/j/`, 9 `/de/offene-stellenangebote/j/`), 0 gone, 50 requests, exit 0; title, place, dates and category filled on 48 of 48, the client named on 0 of 48, `contacts_withheld` on 48 of 48 (`owningCm` on every advert), no «@» in the output** · 2026-12-29 -->
<!-- witness: emitted against the listing's `totalItems` and the sitemap's job rows — printed by every run · 2026-12-29 -->

**Measured 2026-12-27 (#2983), built 2026-12-29.** `academicwork-no.md` already named `.ch` as the same stack under another tenant. **Academic Work** is a staffing and recruitment agency: it posts its clients' roles, mostly without naming the client.

**Rules** (2026-12-27): `robots.txt` (200, 319 B) allows `/` and refuses `/api/`, `/admin/`, `/_next/`, `/public/` and the `auth` paths. It declares `Sitemap: https://www.academicwork.ch/sitemap.xml`. No `Crawl-delay`; the 2 s pace is ours.

**Terms: `no-clause`** (`/qui-sommes-nous/conditions-dutilisation`, linked from the root's footer, read 2026-12-29 08:28:24Z).
- They cover the candidate account, what it gives access to, user content, ending the agreement, personal data, liability, changes, and Swiss law.
- **Nothing on automated access, copying or reuse of the adverts**, as on `.no` and `.se`.

## What `--host ch` changes in `academicwork.py`

- **Two advert paths.** The board entry names `/offres-emploi/j/` (French, the default) and, in `more`, `/de/offene-stellenangebote/j/` (German). Both are matched in the sitemap and by `ad`, and each is asked with its own `Accept-Language`. A row's `language` is its path's; an advert's `language` is what the advert says (4 French-path adverts are written in English).
- **The listing** is `/offres-emploi`, which states `totalItems` (48 on 2026-12-29). The sitemap is the inventory, and every run prints both.
- **Swiss telephone numbers are scrubbed** from the texts: `+41 44 123 45 67`, `+41 (0)44 …`, `044 123 45 67`, `079 …`.
- **`owningCm`** is on every advert, and on `.ch` it carries the office's mailbox rather than a person's. It is never emitted, and `withheld_fields` says so.
- `.no` and `.se` are unchanged.

**Not established:** how many of the 48 are also on jobup or job-room. One was seen on both on 2026-12-27.

**Tests:** `tests/test_academicwork_ch.py`, offline, on fixtures from the bodies of 2026-12-29 (`tests/fixtures/academicwork-ch-*`):
- **The sitemap:** its 48 job rows and 3 other rows, verbatim.
- **The listing and two adverts (one per path):** the flight chunks the parser reads, verbatim, re-wrapped in one push. The office e-mail, `employeeRef` and the office telephone were replaced. **The records they give equal those of the full bodies.**
