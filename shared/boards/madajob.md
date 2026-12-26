# Board adapter — Madajob (`madajob.mg`, Madagascar, #2928): the recruitment agency's public list of open offers, every offer in the page's React flight data; `madajob.py` reads that page

<!-- verified: 2026-12-26 -->

<!-- hosts: madajob.mg -->
<!-- script: madajob.py -->
<!-- countries: MG -->
<!-- terms-read: no-clause · https://madajob.mg/conditions-utilisation · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:12:12Z): HTTP 404 with a 9 411 B Next.js error page — no rules, with certainty; no `Crawl-delay`. `/jobs` (2026-12-26 02:23:39Z, 421 251 B, md5 6b7f7a9ea028): «74 offres ouvertes», 74 offer objects in `self.__next_f`, 74 links `/jobs/<slug>`, the two sets of slugs equal; all `published`, none internal; `company_display_mode` «madajob» and `client` null on all 74; CDI 39, CDD 22, INTERIM 13; Antananarivo 70, Antsiranana 3, Antsirabe 1. The only list page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: second source on the same quantity — «74 offres ouvertes» against 74 objects and 74 links on the same page · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Madagascar named it «à
construire», with no card and no issue. Madajob is a recruitment and staffing agency («Depuis
2008»); the site runs its own ATS («Madajob ATS»).

## What the script reads

`/jobs`, once: the page holds every open offer, with no pager.

- **The offers** are JSON objects in the React flight data (`self.__next_f.push([1, "…"])`,
  decoded and joined), each starting `{"id":"<uuid>","org_id":…}`.
- **Each published, non-internal object becomes one record:** the title, the place
  (`location`), the contract (`contract_type`), `workplace` (`on_site`, `hybrid`), the
  department and `posted` from `published_at`.
- **`url`** is `/jobs/<slug>`, checked against the links on the page; the ledger id is the uuid.
- **An agency board:** `employer` is null and `agency` is the display name. The description
  teaser is never carried; an e-mail address or a telephone number in a title is withheld and
  declared.
- **Partial runs (exit 6):** an object with no title or not linked on the page, or fewer objects
  than the page states. A page with no object is a misreading.

## Terms of use

*Read 2026-12-25 17:27:41Z* on `/conditions-utilisation` (updated June 2026): «L'accès au site
est libre»; the user undertakes to give accurate information and to use the service «conformément
à la loi». No clause names automated access or copying. The result is `no-clause`: a user reads
for their own search, and every record names its source.
