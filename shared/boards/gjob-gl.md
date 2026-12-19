# Board adapter — Det Grønlandske Sundhedsvæsen (`gjob.dk`, Greenland, #2495): the public health service's own list of 100 open posts, one JSON answer without an account; `gjob.py` emits every post before its deadline, and checks the round hundred field by field

<!-- verified: 2026-12-19 -->

<!-- hosts: gjob.dk, gjob.gl -->
<!-- script: gjob.py -->
<!-- countries: GL -->
<!-- terms-read: no-clause · https://gjob.dk/cookies-og-privatlivspolitik/ · 2026-12-19 -->
<!-- content: measured · `robots.txt` 404 (13:12:23Z). `/sog-job/` (13:12:38Z) is a Vue page whose own `/dist/scripts/app.bundle.js` calls `GET /api/mindkey/getjoblistvacancies`. That answer (13:13:01Z, 67 820 B): **100 posts, 100 distinct ids**, deadlines 2026-12-20 to 2027-06-01, none past; 42 nurses and radiographers, 15 doctors, 12 social and health assistants. The page's filter `?fieldsOfWork=SYGE/RAD` gave the same 44 nurses. **Live run 13:15:06Z: 14 fields of work asked, 0 posts added, 100 emitted, exit 0** · 2026-12-19 -->
<!-- witness: the union of the 14 fields of work the page offers, equal to the unfiltered list; checked whenever that list reaches 100 · 2026-12-19 -->

**Found by the pilote's coverage of thin countries** (2026-12-19). Greenland already had the
government's portal (`suli.md`) and Sermitsiaq/AG's (`sjob-gl.md`). The health service is the
country's largest employer of nurses and doctors, and its health job ads say it takes
applications only through gjob.dk.

## What the script reads

One `GET` of `/api/mindkey/getjoblistvacancies`, the call the page itself makes on load. It
needs no login, key or token. Each post gives its title, profession, workplace (a hospital, a
health centre or a region), publication date, deadline and teaser. `url` is the page's own link
for one post, `/sog-job/?page=details&VID=<id>`.

- **The round hundred.** 100 rows is a number a server might cap at. At 100 rows or more, the
  script also asks every field of work the page offers (`/api/mindkey/getjoblistfilters`) and
  emits the union. The run is partial if one field also answers 100 rows or more, or if a post
  carries no field the page offers. On 2026-12-19 the union added nothing.
- **Deadlines.** `closes` is the deadline, and a post whose deadline has passed **in Nuuk**
  (taken as UTC−2) is not emitted.
- **Partial runs.** `success: false`, an empty list, an unreadable row or a duplicate id make
  the run partial.
- **No contact details.** No teaser held an e-mail or a telephone number. The emitted text is
  scrubbed of both all the same, and a scrub is declared.

## Terms of use

*Read 2026-12-19 for #2273.* The site links only «Cookies og privatlivspolitik», which covers
cookies and personal data. It has no clause on access, copying or automated use. The result is
`no-clause`, and it is not a permission.
