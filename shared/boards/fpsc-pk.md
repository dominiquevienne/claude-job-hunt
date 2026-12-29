# Board adapter — Federal Public Service Commission (`www.fpsc.gov.pk`, Pakistan, federal civil-service recruitment): the advertisements its two sections send in their own page data — **1 on 2026-12-29, while both pages render «No active Jobs»**

<!-- verified: 2026-12-29 -->

<!-- hosts: www.fpsc.gov.pk -->
<!-- script: fpsc_pk.py -->
<!-- countries: PK -->
<!-- terms-read: no-clause · https://www.fpsc.gov.pk/ · 2026-12-29 -->
<!-- content: measured · **the bodies of 2026-12-29 (08:09:53Z `/`, then `/Jobs?section=GR` and `/Jobs?section=CSS`), read through `fpsc_pk.py list` offline: 1 advertisement emitted (id 105, met in both sections), 0 unreadable, 3 requests; both pages render «No active Jobs available in this section.»; **live run 08:23:18–08:23:23Z** (`fpsc_pk.py list`, TLS verified through the host's own intermediate): exit 0, 3 requests, the same 1 advertisement, the same render stated for both sections** · 2026-12-29 -->
<!-- witness: none — the pages state no total, and what they render («No active Jobs») contradicts what their data holds (1); the run says both · 2026-12-29 -->

**What it is.** The FPSC runs recruitment to Pakistan's federal civil service. The press names it as the source of the federal advertisements, for example «Phase-3/2026», some 524 posts, closing on 2026-08-31. Its address came from a search, not composed.

**TLS** (owner, Q100 «a», 2026-12-27; #2513).
- **The fault:** the server sends its leaf (`CN=fpsc.gov.pk`, valid 2026-09-08 → 2027-03-25), then a **wrong** intermediate («GoGetSSL RSA DV CA») instead of the leaf's issuer «GoGetSSL RSA DV SSL CA 2». So our client answered `CERTIFICATE_VERIFY_FAILED` (2026-12-19, 2026-12-25).
- **The fix:** that issuer was fetched from the leaf's AIA URL, `http://crt.sectigo.com/GoGetSSLRSADVSSLCA2.crt` (2026-12-29), and passed four checks. It sits in `_tls.CHAINS` for `fpsc.gov.pk` and `www.fpsc.gov.pk` only. **Verification is not lowered**, and a false leaf is still refused under test.

**Rules** (2026-12-29 08:09:45Z): `/robots.txt` is **404**, an IIS «not found» page, so there are no rules, for certain.

**Terms: `no-clause`** (2026-12-29).
- **The only terms on the site** are the root's «Disclaimer» popup: «Official website of FPSC is primary source of information for candidates…». It says nothing on automated access.
- **A web search** found a «Terms | Privacy» footer only on `test.fpsc.gov.pk`, another host that the production site doesn't link. It was not followed (pilot, 2026-12-29).

## The adapter

- **The route:** the root links the two sections, «Jobs/ Advertisements» (`/Jobs?section=GR`) and «Advertisements (MPT/ CSS)» (`/Jobs?section=CSS`). Those links are read from the root, never composed.
- **The data:** each section is a Next.js page that **sends its own data** in its flight payload: `initialJobs`, with `id`, `title`, `category`, `date`, `expiryDate` and a `description` linking the advertisement's PDF. It is read as `data-page` is on an Inertia site (pilot, Q12 «a», 2026-12-29).
  - The two sections carry the same items, so an item is counted once, by id.
- **What the page shows is not what it sends.** On 2026-12-29 both sections **render** «No active Jobs available in this section.». Their data carries **one** advertisement: id 105, «Situation Vacant for the posts of QA Manager and Procurement / Inventory Officer», 2026-12-18 → 2027-01-01, category «Others». **Every run says, per section, what the page renders and how many items its data holds.**
- **The record:**
  - the id and the title;
  - the advertisement's PDF as the address (the section page if no PDF on this host is linked);
  - `posted` (the item's `date`) and `closes` (its `expiryDate`);
  - the category and the section as tags, country PK.
  - **`employer` stays empty:** the data doesn't name it (the FPSC recruits for federal bodies, and the PDF names them).
- **Expiry:** an item past its `expiryDate` is counted and not emitted, unless `--all`. On its last day it is still emitted.
- **What does not read:** a section the root doesn't link, a page that fails or carries no data that reads, an item without an id, a title or a dated `date`. Each is counted, and the run exits 6. A root that links neither section is a misreading, not an empty board (exit 2).
- **Not read:**
  - **the advertisement PDFs**, including the «Consolidated Advertisement» PDFs that list many posts each (a separate issue, to build when a real PDF is linked);
  - the application host `cp.fpsc.gov.pk`;
  - the results, syllabi and notices;
  - `test.fpsc.gov.pk`.

**Tests:** `tests/test_fpsc_pk.py`, offline, on verbatim slices of the three bodies (`tests/fixtures/fpsc-pk-*.html`): the root's two section links, and from each section its rendered paragraph and the one flight chunk carrying `initialJobs`. **No person is named**: the data names posts and a PDF.

## Before the fix (2026-12-19, 2026-12-25)

`bin/fetch-body.py https://www.fpsc.gov.pk/robots.txt` gave `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate` twice. Nothing else was requested until the owner's Q100.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12). The provincial commissions run their own sites: `ppsc-pk.md` for Punjab, `kppsc-pk.md` for Khyber Pakhtunkhwa.
