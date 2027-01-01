# Board adapter — Advance Africa (`www.advance-africa.com`, a page per country; ten countries read) — `advanceafrica.py`, each country page's job links by their own deadline: **1 729 read, 440 open and emitted across ten pages (2026-12-23)** (#2825)

<!-- verified: 2026-12-23 -->

<!-- hosts: www.advance-africa.com -->
<!-- script: advanceafrica.py -->
<!-- countries: SS ET KE MW NG RW ZA TZ UG ZM -->
<!-- terms-read: none-found · https://www.advance-africa.com/ · 2026-12-23 -->
<!-- content: measured · **`advanceafrica.py list --country <CC>`, 2026-12-23, under Claude-User, one page each, as job links read / open and emitted / past: South Sudan 16:07:47Z 12/3/9; Ethiopia 16:41:11Z 11/6/5; Kenya 16:42:01Z 1 548/345/1 200, exit 6 — 3 deadlines did not read («30 Apply 2027», «14 Janury 2027», «20 Janua 2027»; the two misspelt months now read by their first three letters); Malawi 3/1/2; Nigeria 59/32/27; Rwanda 12/9/3; South Africa 25/12/13; Tanzania 6/3/3; Uganda 46/26/20; Zambia 7/3/4 (16:41:17–16:41:28Z), each exit 0.** Ghana's page (16:41:12Z) read 2 job links, both past their deadline: not declared · 2026-12-23 -->
<!-- witness: none — no page states a total; the job links were counted on each · 2026-12-23 -->
<!-- route: http · 440 · 2026-12-23 -->
<!-- counts: SS 3 · ET 6 · KE 345 · MW 1 · NG 32 · RW 9 · ZA 12 · TZ 3 · UG 26 · ZM 3 · 2026-12-23 -->

**What it is:** Advance Africa, a site of jobs and scholarships for Africa with one page per country. Its home page links
pages for Ethiopia, Ghana, Kenya, Malawi, Nigeria, Rwanda, South Africa, South Sudan, Tanzania, Uganda and Zambia. Found on
2026-12-23 by a web search during the pilote's coverage pass on South Sudan (3 adapters before this one). Issue #2825.

## The rules and the terms

- **`robots.txt`** (16:06:44Z, 200, 1 754 B): the `*` group refuses `/cgi-bin/`, `/bin/`, `/dyn/`, `/objects/`, `/help/`
  and PDFs. The country pages are open. Its `Crawl-delay: 30` lines are written for bingbot, msnbot and other named
  agents, not for `*`. Our `Pace` keeps 2 s, and a run reads one page.
- **Terms:** the home page (16:06:51Z) links no terms, conditions, legal or privacy page: `none-found`.

## The route

- **The page:** `/Jobs-in-South-Sudan.html`, linked from the home page. It groups links under «Daily Jobs in South Sudan
  - <weekday> <date>» headings, and mixes job links with scholarships, fellowships, awards and grants.
- **What counts as a job:** a link whose own text reads «<title> Jobs[ in South Sudan] - Apply by <day> <Month> <year>».
  A link without «Jobs» before «- Apply by» is not a job. On 2026-12-23 there were six such links (awards, fellowships,
  a research grant), and none was read as a job.
- **Deadlines:** the deadline is the link's own. A job past it is counted and not emitted. The job's own page is never
  fetched.
- **The ledger key is `advanceafrica:<page slug>`.**
- **Ten countries are exercised** (the pilote's order, 2026-12-23: run the home page's other country pages once, declare
  those read with at least one job). Every page the home page links was run once. Ghana's read 2 job links, both past
  their deadline, so it is not declared.
- **Kenya's page is large** (1 548 job links on one page, back to old deadlines) and writes some deadlines with typos.
  - **A month reads by its first three letters**, so «Janury» and «Janua» read as January.
  - **A word that is no month** («30 Apply 2027») does not read. The run names it and exits 6.
- **Exit codes:** a page with no job link exits 6 (indeterminate, not a zero), and so does a deadline that does not read.
