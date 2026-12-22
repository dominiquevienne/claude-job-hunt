# Board adapter — eKonkurs ADS FBiH (`ekonkurs.adsfbih.gov.ba`, Bosnia and Herzegovina, #2708): the open civil-service competitions of the Federation of BiH — its ministries, cantons and municipalities — read from the portal's own table (40 of 40 on 2026-12-22)

<!-- verified: 2026-12-22 -->

<!-- hosts: ekonkurs.adsfbih.gov.ba, www.adsfbih.gov.ba -->
<!-- script: adsfbih.py -->
<!-- countries: BA -->
<!-- terms-read: none-found · https://ekonkurs.adsfbih.gov.ba/BS/Home/Stranica/6 · 2026-12-22 -->
<!-- content: measured · **live run of `adsfbih.py list`, 2026-12-22 10:21:40–10:21:46Z, exit 0: 40 open competitions read of the 40 the table states**; title, employer and publication date on all 40, deadline on 27 (the 13 without one were published 15–22.12); published 2026-12-02 to 2026-12-22, deadlines 2026-12-22 to 2027-01-06 · 2026-12-22 -->
<!-- witness: `recordsTotal` of the same POST, read on every run · 2026-12-22 -->
<!-- route: http · 40 · 2026-12-22 -->

**The Federation's competition portal.** The Civil Service Agency of the Federation of BiH
(Agencija za državnu službu FBiH) runs the civil-service competitions of the Federation's
ministries, cantons and municipalities. The State agency (`ads.gov.ba`, `ads-gov-ba.md`) does
not cover them, and neither does Republika Srpska's.

**How the address was found:** the competition text of Ilidža municipality, 2026-03
(`opcinailidza.ba/skladiste/2026/03/Tekst-konkursa-integralni-211-1.pdf`, read by
`bin/fetch-body.py` on 2026-12-22 at 10:19:10Z) names `www.adsfbih.gov.ba` and
`https://ekonkurs.adsfbih.gov.ba` as the channel for applications. Nothing was composed.

**Rules:** `robots.txt` answers **404** on both hosts (10:19:15Z), a certain absence of rules.

## Terms, read first

From the two roots (10:19:22–23Z), the only page of the kind is «Privatnost i kolačići»
(`/BS/Home/Stranica/6`, 10:19:54Z, 200). It is a privacy policy about personal data. It
says nothing of automated access, copying or reuse of the competitions. Class `none-found`.

## The adapter (2026-12-22, #2708)

`adsfbih.py list` replays the home page's DataTables source: `POST /BS/Home/LoadDataKonkursi`,
server side, 10 rows a page.

- **The form** is the page's own: its five column descriptors, its order (column 4, the
  deadline, descending), its filter fields, and `otvoren=true` for the open competitions. A
  POST without the column descriptors answered `{"success": false, "greska": "Greška!"}`
  (10:20:13Z).
- **No token:** the page sets no CSRF field and no `ajaxSetup`, so Q60 applies (owner,
  2026-12-14: a public POST may be replayed). The guard sends nothing but this one address.
- **The walk** goes page by page until `recordsTotal`, with a ceiling of 60 pages. A walk that
  ends short exits 6, and a row not «Otvoren» is set aside and counted.
- **The record:** id; address `/BS/Home/Konkurs/<Id>`, never opened; title (`Naziv`);
  employer (`Organ`); `posted` (`DatumObjave`); `closes` (`Datum`). The dates are `/Date(ms)/`
  at local midnight in Sarajevo. Two hours added to the UTC instant give the local day in
  both seasons.
- **A deadline can be empty**: 13 of 40 on 2026-12-22, all recent. The notices count the
  deadline from publication in the Federation's gazette, so `closes` is then `None`.
