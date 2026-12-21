# Board adapter — Radio Okapi (`www.radiookapi.net`, DR Congo): the «Offres d'emploi» section of the UN mission's radio, where job ads share one list with contract awards and calls for tender — **7 job, 11 set aside, 2 undetermined of the 20 notices on the first two of 352 pages, 2026-12-21**; adapter `radiookapi.py` (#2647)

<!-- verified: 2026-12-21 -->

<!-- hosts: www.radiookapi.net -->
<!-- script: radiookapi.py -->
<!-- countries: CD -->
<!-- terms-read: none-found · https://www.radiookapi.net/ · 2026-12-21 -->
<!-- content: measured · **`radiookapi.py list --pages 2`, 2026-12-21 03:18:38–03:22:09Z, exit 0: 2 list pages of the 352 linked, 20 distinct notices, 20 read: 7 job, 11 set aside, 2 undetermined, 0 unread; job ads dated 2026-09-25 to 2026-12-18** · 2026-12-21 -->
<!-- witness: ten notices on each page read, the size of a full page here, against the pager's last page (351) · 2026-12-21 -->
<!-- route: http · 9 · 2026-12-21 -->

**What it is:** Radio Okapi, the radio of the UN mission in the DR Congo (MONUSCO). The root links its «Offres
d'emploi» section (`/offre-demploi`), where NGOs, state companies and ministries publish notices. Found by the
national pass on the DR Congo (2026-12-21). Issue #2647.

**Rules (`robots.txt`, 2026-12-21 02:45Z):** Drupal's default file, one `*` group that refuses only Drupal's own
paths (`/admin/`, `/search/`, `/node/add/`…), and **`Crawl-delay: 10`**, which the adapter applies between requests
(`Pace` reads it from the rules). No AI agent named.

**Terms: `none-found`.** The root links no terms of use. The only rules text it links,
`/page/charte-de-bonne-conduite` (read 02:45:52Z), governs readers' comments. The record keeps the title, the date,
the address and the sort, never the text of a notice.

**THE SORT IS A READING OF THE TEXT, NOT A FIELD THE SITE WRITES.** Job ads, contract awards and calls for tender
are one Drupal content type (`node-type-offre-d-emploi`) with one field (`body`); measured on `node-291415` (a job ad)
and `node-290914` (an award) at 03:01Z, nothing structural tells them apart. So, by the pilot's decision on #2647,
each notice's BODY (never the title alone) is searched, accents and case folded, for two closed lists of phrases
taken from real notices:

- **set aside:** «attribution du contrat / du marché», «appel(s) d'offre(s)», «invitation à soumissionner»,
  «manifestation d'intérêt», «avis de marché», «demande de cotation / de prix / de proposition(s)»;
- **keep:** «avis de recrutement», «offre(s) d'emploi», «appel à candidature(s)», «vacance de poste», «nous
  cherchons», «recrute», «titre du poste», «lieu d'affectation».

Only keep → emitted with `kind: job`. Only set aside → counted, not emitted. **Neither or both → emitted with
`kind: undetermined`** and counted, so a notice is never silently lost nor passed off as a job. The run states the
three counts against the notices read. A consumer that wants only job ads filters on `kind`.

**What the run read (2026-12-21):** of the 20 notices on pages 0–1, **7 job** (CICR, GiveDirectly, ENGIP-RDC, the
Ministry of Finance's call for candidates, three DRC Gold Trading posts), **11 set aside** (3 contract awards, 7
calls for tender, and «ENGIP-RDC SA recrute un bureau d'études», a consultancy tender whose body states it), **2
undetermined** (a business survey and a news article about a trade fair, which neither list names). The list goes back
years: 352 pages linked, 10 a page.

**Route:** `/offre-demploi` → the pages it links as `/offres-demploi/page/135?page=N`, lowest unread first, up to
`--pages` (default 1) → each notice page for its body. No address is composed. A full run is 352 pages and about
3 500 notices at 10 s each: not a nightly sweep; `--pages 2` covers about two months.
