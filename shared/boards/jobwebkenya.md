# Board adapter — JobWebKenya (`jobwebkenya.com`, Kenya): shipped as `jobwebkenya.py` — **the list pages alone, at the 60 s the host asks, 2 pages by default; no closing date is read, and «Today: N Jobs» is the archive, not the open adverts**

<!-- verified: 2026-12-12 -->

<!-- hosts: jobwebkenya.com -->
<!-- script: jobwebkenya.py -->
<!-- countries: KE -->
<!-- terms-read: none-found · https://jobwebkenya.com/ · 2026-12-11 -->
<!-- content: measured · **`checked_run.py run jobwebkenya.py list` (default sample), 2026-12-12 09:21:39–09:22:40Z, exit 0, contract held: 2 list pages, stopped as a SAMPLE, 42 rows read, 37 emitted, all posted 2026-12-11; 5 «Submit CVs» calls set aside; 0 cards unread, 0 internships** · 2026-12-12 -->
<!-- witness: the site states «Today: 6229 Jobs» (6 214 on 2026-12-10, 6 216 on 2026-12-11) and its pager goes to page 266, whose older pages hold adverts of 2024: it counts the published archive, so it is printed and never compared · 2026-12-12 -->

**What it is:** a WordPress job board for Kenya. It relays vacancies of companies, NGOs, schools and public bodies,
about twenty a day.

**The rules:** `robots.txt` refuses everything to `trovitBot` and asks every other robot for `Crawl-delay: 60`. Nothing
is refused to us. The delay is a written directive and the script keeps it, so a page costs a minute. Never requested:
`recruit.jobwebkenya.com` (the employers' paid side), `/submit/`, the CV and job-seeker sections, `wp-login.php`, and
the advert pages themselves.

**The terms: none found, with one reservation.** On 2026-12-11 the home page (06:27:24Z) and «About Us», `/us/`
(06:29:54Z), were read. The home page links no terms of use. «About Us» says nothing about automated access or
copying. **The only legal page the site links is `/privacy-policy/`, and it answers 403 to us**: to our client on
2026-12-10 between 13:55Z and 13:57Z, and in a tab at 17:47:37Z («Error 403 - Forbidden»). It has not been requested
since. **We do not know what it says**, so a clause about automated access in it cannot be ruled out. Local copies of
the two pages read: `conditions-lues/jobwebkenya-home.html` and `jobwebkenya-us.html`, with their provenance.

**The route:** `/`, then the next page each page writes: `/jobs/page/N/`, 21 cards a page plus an advertising slot,
newest first. A card gives the title («Role at Employer»), the URL, the place and the date it was posted. Page 1
writes its next page as «Next page», the pages after it in a WordPress pager, «Next». **The default reads 2 pages**,
about a minute. `--max-pages N` sets another size; `--full` walks until a page is wholly older than `--max-age` (60
days by default), at a minute a page.

**No closing date is read.** It is only on the advert's own page, and opening each advert would cost 21 minutes a list
page. So an advert is emitted when it was posted at most `--max-age` days ago, `closes` is always null, and **an advert
closed before that age is emitted as if open**. Each run says so. Check the advert's page before applying.

**Set aside, each class counted:** adverts posted more than `--max-age` days ago; «Submit CVs – New Recruitment at …»,
which invites a CV and names no post (5 of 42 on 2026-12-12); tenders, scholarships and job-seeker posts, by their
title. **Internships are emitted**, with `internship: true`, and counted apart. None was in the 42 rows of 2026-12-12.

**Not believed:** the job type. All 21 cards of 2026-12-11 said «Full-Time», so it reads as the site's default and is
never emitted. The place is often just «Kenya».

**The record:** id (the URL's slug), title, employer (the words after the last « at » of the card's title; null without
one), location, internship, posted, closes (null). No advert text is read.

**Not established:** the number of open adverts (`--full` was not run, and no closing date is read); whether a card's
employer is always the advertiser. The country is the board's: an advert for a post outside Kenya would still say `KE`.

**Ticket:** #2210 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
