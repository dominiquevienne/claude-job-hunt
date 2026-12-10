# Board adapter — JobWeb Uganda (`jobwebuganda.com`, Uganda): shipped as `jobwebuganda.py` — **the written pager, each advert opened for its closing date, at the 30 s the host asks; «Today: 606 Jobs» is the archive since 2020, not the open adverts**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobwebuganda.com -->
<!-- script: jobwebuganda.py -->
<!-- countries: UG -->
<!-- terms-read: none-found · https://jobwebuganda.com/ · 2026-12-10 -->
<!-- content: measured · **`jobwebuganda.py list` (default sample), 2026-12-10 07:33:51–07:49:53Z, exit 0: 3 list pages of 61, 30 rows read and 30 adverts opened, 0 unread: 15 emitted, 15 closed set aside (7 by the advert's own text, 8 by `validThrough` alone), 0 of any other class; 576 of the 606 rows stated were not read.** Of the 15 emitted, 12 state their closing date in the text · 2026-12-10 -->
<!-- witness: the site states «Today: 606 Jobs» on every page. Pages 1, 30 and 61 read the same number, page 30 holds adverts of June 2020 and page 61, the last, 4 adverts of March 2020: it counts the published archive, never the open adverts, so it is printed and not compared as equal · 2026-12-10 -->

**What it is:** a WordPress job board for Uganda. It relays vacancies of companies, NGOs and public
bodies, a batch of about 10 to 20 every few days. JobWeb Rwanda has its own card and script.

**The rules:** `robots.txt` is two lines, `User-agent: *` and `Crawl-delay: 30`. Nothing is refused. The
delay is a written directive and the script keeps it. `/submit-job/`, the application form under each
advert and `admin-ajax.php` are never requested.

**The terms:** none found on 2026-12-10 (13:47Z). The home page links a privacy policy and an «About Us» page;
both were read and neither says anything about automated access or copying.

**The route:** `/jobs/`, then the `/jobs/page/N/` each page writes: 10 cards a page, newest first, with
the title, the URL and the date. The closing date is only on the advert, so each advert costs one
request. **The default is a declared sample of 3 list pages**, about 33 requests and 17 minutes.
`--max-pages N` sets another size. `--full` walks until a list page is wholly older than `--max-age` (60
days by default). On 2026-12-10 pages 1 to 11 all held adverts less than 60 days old, so `--full` takes
more than an hour. An advert older than the cut whose own closing date is still ahead is not reached.

**The closing date:** the advert's own text comes first («Application Deadline: 20th December 2026»).
When the text gives none, the page's `JobPosting.validThrough` is used, and `closes_from` says which of
the two it is. They can differ: one Ikaya Restaurant advert says 8 December in its text and 31 December
in `validThrough`. It is also wrong the other way: 4 of the 15 adverts emitted in the sample state 18 or
22 December in their text while their `validThrough` is 6 or 12 December. So a date with
`closes_from: validThrough` is weak, and **some of the 8 adverts set aside by `validThrough` alone may
still be open**. Those 8 pages were read again: none writes a date. The run names their ids. When a text holds two deadlines, the later one is kept. An
advert that closes today is still open.

**Values of the site that are not believed:** on 9 of 9 adverts opened, for 9 different employers, the
`JobPosting` gives the same salary (479669 to 3426212 UGX) and the same address (KAMPALA). They are
defaults of the site and are never emitted. The job type of the page («Full-Time») contradicted the text
of one advert («Short-Term Contract»). So `location`, `employment_type` and `openings` come only from
labelled lines of the advert, or from the title for `openings`, and are null when there is none.

**The employer** is the one the site names. It can be wrong: an advert filed under «Old Mutual» is, by
its text, Deli Group's. `employer_in_text` is false when the text never holds a significant word of the
employer's name, and the run prints those ids. The field is a warning, not a correction.

**Set aside, each class counted:** closed adverts; adverts with no date at all and older than
`--max-age`; tenders, scholarships, job-seeker posts and adult adverts, by their title, without opening
them; round-ups, told by their page, which links to several adverts. The round-ups seen are of 2020.

**The record:** id (the WordPress post), title, URL, employer, category, location, employment type,
openings, posted, closes, where the closing date comes from, and the length of the description. The text
is never emitted: it can hold a name or an address to write to. An e-mail or a telephone number written
in an emitted field is replaced and declared in `withheld_fields`. A person's name written in a title
would not be caught; none was seen. A title can also hold a condition on the applicant («Females
Only»): it is emitted as the site writes it.

**Not established:** the number of open adverts on the whole board (`--full` was not run); why the pager
holds 604 rows (60 pages of 10 and 4 on the last, if every page is full) while the counter says 606. The
country is the board's: an advert for a post outside Uganda would still say `UG`.
