# Board adapter — Advance Africa (`www.advance-africa.com`, a page per country; run on South Sudan) — `advanceafrica.py`, the country page's job links by their own deadline: **12 read, 3 open and emitted, 9 past their deadline (2026-12-23)** (#2825)

<!-- verified: 2026-12-23 -->

<!-- hosts: www.advance-africa.com -->
<!-- script: advanceafrica.py -->
<!-- countries: SS -->
<!-- terms-read: none-found · https://www.advance-africa.com/ · 2026-12-23 -->
<!-- content: measured · **`advanceafrica.py list --country SS`, 2026-12-23 16:07:47Z, exit 0, under Claude-User: `/Jobs-in-South-Sudan.html` (linked from the home page), 12 job links read, 3 emitted (deadlines 2026-12-31 to 2027-01-28), 9 past their deadline (from 2026-05-21), 0 unreadable.** NGO and UN-mission jobs mixed on the page with scholarships and awards, which are not read as jobs · 2026-12-23 -->
<!-- witness: none — the page states no total; 12 job links were counted on it · 2026-12-23 -->
<!-- route: http · 3 · 2026-12-23 -->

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
- **One country is exercised.** The other country pages the home page links are not declared until a run reads them.
- **Exit codes:** a page with no job link exits 6 (indeterminate, not a zero), and so does a deadline that does not read.
