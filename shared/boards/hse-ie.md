# Board adapter — HSE jobs (`about.hse.ie/jobs/job-search/`, Ireland): the Health Service Executive's job search, the State's largest employer — **180 open competitions read on 2026-12-21, the total the board states**

<!-- verified: 2026-12-21 -->

<!-- hosts: about.hse.ie -->
<!-- script: hse_ie.py -->
<!-- countries: IE -->
<!-- terms-read: no-clause · https://www2.hse.ie/disclaimer/ · 2026-12-21 -->
<!-- content: measured · **`hse_ie.py list`, 2026-12-21 03:54:04–03:54:39Z: 18 pages, 180 items of the 180 stated, 0 unreadable; Health and Social Care Professionals 48, Nursing and Midwifery 38, Patient and Client Care 37, Management/Admin/ICT 31, Medical and Dental 22, General Support 4; a county on all 180; posted 2026-02-06 to 2026-12-18** · 2026-12-21 -->
<!-- witness: «Showing 1 to 10 of 180 results», the board's own total · 2026-12-21 -->

**What it is:** the job search of the Health Service Executive, the State's largest employer (over 150 000 staff). It also carries adverts placed on behalf of the bodies the HSE funds («Section 38»), which the advert page says are «not with the HSE». Added by issue #2655, during the pilot's national pass of 2026-12-21. The addresses `hse.ie/eng/staff/jobs/job-search`, attested by search results, redirect here.

**Rules** (2026-12-21):
- **`www.hse.ie` and `www2.hse.ie`:** Cloudflare managed, `User-Agent: *` / `Content-Signal: ai-train=no, search=yes, ai-input=yes` / `Allow: /`. `ClaudeBot` is refused by name; `Claude-User` is not named, so the requests go as Claude-User (decision of 07.09).
- **`about.hse.ie`:** `*` refuses only `/api/v2/download-file/file_based_publications/` and `/hcp-publications/`, so the list is open and certain.
- No `Crawl-delay`.

**Terms:** the root links `www2.hse.ie/disclaimer/` and `/privacy-statement/`, both read on 2026-12-21. Neither names robots, scraping or a limit on copying, so `no-clause`.

## The adapter

- **The route:** the list, newest first. `/jobs/job-search/?page=N` from 1, ten a page, under «Showing 1 to 10 of 180 results». The stated total ends the walk; the walk also stops at the page cap (25) or at a page with no item.
- **An item gives** its title (with the competition's reference), «Category», «County» and «Date posted».
- **What is not emitted:**
  - No employer: an advert may be placed for a funded body, and only the advert page says so.
  - No closing date: only the advert page gives it.
- **No advert page is opened.** The advert page also names the recruiters and their e-mail addresses.

**Tests:** `tests/test_hse_ie.py`, offline.
