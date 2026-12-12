# Board adapter — Abacus Job Portal (`app.jobportal.abaservices.ch`), the ATS of the Swiss ERP Abacus: the publications of one employer, shipped as `abacus.py` — **two employers read, 59 and 2 publications**

<!-- verified: 2026-12-12 -->

<!-- hosts: api.jobportal.abaservices.ch, app.jobportal.abaservices.ch -->
<!-- script: abacus.py -->
<!-- countries: CH -->
<!-- terms-read: none-found · https://app.jobportal.abaservices.ch/ · 2026-12-12 -->
<!-- content: measured · **`abacus.py list`, 2026-12-12 08:49Z, exit 0 twice: BDO (`3505fa5b-…`) 57 emitted of 59 publications, the other 2 unsolicited-application entries set aside; FFHS (`90ecc09f-…`) 2 of 2.** One advert read by `ad`, the same found open by `check` · 2026-12-12 -->
<!-- closure: detail · an unknown publication answers `{}` with HTTP 200, read as closed; one made-up id asked once, 2026-12-12 at 08:46Z. A publication past its `PublicationEndDate` is closed too. No publication known to have been withdrawn was read · 2026-12-12 -->
<!-- witness: none: the portal states no total; one answer carries the whole list · 2026-12-12 -->

**What it is:** the job portal that comes with the Abacus ERP. Swiss SMEs, communes, schools and clinics publish on it. One employer
at a time, by its **portal id**, a UUID. **There is no directory**: the id is in the address of any advert of the employer
(`/job-advertisement/<portal>/<publication>`), and sometimes in its own careers page. A portal can also carry a name
(`/job-overview/LISTA-Jobportal`); the adapter does not turn a name into an id.

**The terms: none for the visitor.** Read on 2026-12-12 in the portal's own script, before any publication:

- **The portal shows its visitors no terms of its own.** Its only «Nutzungsbedingungen» are those of the **REST API**, which an
  Abacus customer accepts when it switches the API on for its own site. They bind that customer, and they sit on
  `media.abacus.ch`, a host we do not ask: not read. The adapter does not use that API (below).
- **The publisher's imprint** (<https://www.abacus.ch/impressum>, read 2026-12-10, #2119) reserves its content against text and
  data mining, «insbesondere im Hinblick auf das Training von künstlicher Intelligenz», and allows display in search results.
  It applies to «unseren Webauftritt, unsere Apps», on `abacus.ch`. The portal, on `abaservices.ch`, neither repeats it nor
  links to it, so it does not bind the portal (owner's rule of 2026-12-11, Q52: the more permissive text applies).
- **Each employer may have terms of its own on its own site.** Read for the two exercised: BDO
  (<https://www.bdo.ch/de-ch/rechtshinweis>, 2026-12-10) asks written consent for public or commercial use; FFHS
  (<https://www.ffhs.ch/de/impressum>, 2026-12-12) has no clause on use. Neither names a robot.

**The rules:** `api.jobportal.abaservices.ch/robots.txt` answers 401, so there are no rules (`certain: False`).
`app.jobportal.abaservices.ch/robots.txt` answers the application's page. No delay is written; 2 s between requests is ours.

**The route:** the one the portal's page script (`custom-elements.js`) calls for its visitors.
`/api/publication/publications?job-portal-id=<portal>` returns every publication of the employer in one answer.
`/api/publication/<publication>` returns one. **Not `/api/extern/v1/job-portal/<portal>/publications`**, which #2119 first
measured: that is the customer's REST API, and some employers' own sites call it.

**Commands:** `list --portal <id or portal address> [--place Zürich] [--max-age 60] [--limit N]`, `ad <url>`, `check <url>`.

**Traps:**

- **An unknown portal and an empty one both answer `[]`, HTTP 200.** On an empty list the adapter asks the portal's styles
  (`/api/jobportals/styles/<portal>`, which the page also loads): 200 for a portal, 404 for an id that is none (one made-up id
  asked once, 2026-12-12 08:46Z). Exit 2 for the second; exit 6 if the styles do not answer.
- **Contacts:** the HR person's name (`HrResponsible*`, 59 of 59 at BDO) and the `Contact` block (a name and a telephone in
  free text) never leave the record; `contacts_withheld` says when one was there.
- **The texts escape their HTML twice.** Only their length leaves, as `description_chars`.
- **`JobTitle` is the published title**; `PositionTitle` is the employer's internal one. `PositionLevelOfEmployment` gives
  one figure (100) where the title says «80-100%»: not emitted.
- **`CompanyCity` is the employer's seat**; the place of work is `PlaceOfWork*`.
- **Unsolicited applications** («Spontanbewerbungen») are standing entries, not openings: counted and set aside.
  Apprenticeships are emitted with `training`.
- `PublicationEndDate` was empty on 59 of 59 at BDO and filled on 1 of 2 at FFHS. Openings stay: 32 of BDO's 57 were older
  than 60 days.
- **BDO's careers page still links an old umantis ATS** that shows no adverts; nothing is concluded from it.
- The City of St. Gallen's job page said on 2026-12-12 that applications were impossible because of «technischer Probleme beim
  Anbieter unserer Bewerbungsplattform», and linked no portal: it was not read.

**Ticket:** #2119 (adapter).

**Never:** the application form, an account, a CV, a contact, the REST API.
