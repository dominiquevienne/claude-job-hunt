# Board adapter — Senjob (`senjob.com/sn/`, Senegal, #2921): a national job board whose list of current offers is server-rendered with ISO dates; `senjob.py` reads every page the pager links

<!-- verified: 2026-12-26 -->

<!-- hosts: senjob.com -->
<!-- script: senjob.py -->
<!-- countries: SN -->
<!-- terms-read: personal-use · https://senjob.com/privacy.php · 2026-12-25 -->
<!-- content: measured · `robots.txt` (2026-12-25 17:11:35Z, 1 148 B, md5 42c75cc00c7a): groups `*` and `googlebot`; `*` refuses the CV areas (`/cvs/`, `/*/cvs/`, `/jobseekers/cvs/`, …), account and confirmation pages and `/abonnes/prix.html`; `/sn/offres-d-emploi.php` permitted with `certain: True`, no `Crawl-delay`, so the 2 s are ours. `/sn/offres-d-emploi.php` (2026-12-26 01:49:58Z, 147 225 B, md5 618182673e66): 40 offer rows, each with its link, title, place and hidden ISO dates (published 2026-12-01 to 12-25, expiring 2026-12-26 to 2027-01-20); a pager linking pages 2–6 and 8; no stated total. The only list page fetched; **no adapter run** · 2026-12-26 -->
<!-- witness: none — the site states no total, so a run can only say how many it read on how many pages · 2026-12-26 -->

**Found by `code` in the #949 relaunch** (2026-12-25): the Atlas page Senegal named it «à
construire», with no card and no issue. Senjob is published by DGCNET («Guindo & Co» in the
footer). The site also has fronts for Côte d'Ivoire, Mali, Burkina Faso, Niger and Guinea
(`/ci/`, …); only `/sn/` is read, so only SN is declared.

## What the script reads

`/sn/offres-d-emploi.php` («Offres en cours»), then `?page=N` for as long as the page links the
next one (at most 20 pages; 40 rows a page, 8 pages linked on 2026-12-26), 2 s apart.

- **Each row becomes one record:** the title (the offer link's text), the place, `posted` and
  `closes` from the ISO dates the page hides beside «Publié: 24 Déc.» and «Expire: 08 Jan.».
- **`url`** is the offer link (`/sn/jobseekers/<slug>_e_<n>.html`), and the ledger id is its number.
- An offer whose expiry is before today (UTC, Senegal's time all year) is not emitted, and the
  summary counts it. The employer is not on the list and is not read; the description is never
  carried. An e-mail address or a telephone number in a title is withheld and declared.
- The block «À LA UNE» above the list repeats three promoted offers; it is not read, and the
  list carries them.
- **Partial runs (exit 6):** the page cap reached with a next page still linked, a later list
  page that does not answer 200 or carries no row, or a row with no link or no title. A first
  page with no row is a misreading.

## Terms of use

*Read 2026-12-25 17:13:24Z* on `/privacy.php` («Conditions d'utilisations de Senjob»): § 8
«La reproduction partielle ou totale des pages Web du site Senjob.com à une autre utilisation
que personnelle est interdite.» No clause names automated access. The result is `personal-use`:
a user reads for their own search, and every record names its source.
