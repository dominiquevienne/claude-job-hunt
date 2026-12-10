# Board adapter — JobsLinking (`jobslinking.com`, Uganda): shipped as `jobslinking.py` — **a WordPress job blog read through the API its pages declare; one post is one row, closed posts and scholarships are counted apart, tenders are never requested — 986 open posts out of 5 606**

<!-- verified: 2026-12-10 -->

<!-- hosts: jobslinking.com -->
<!-- script: jobslinking.py -->
<!-- countries: UG -->
<!-- terms-read: personal-use · https://jobslinking.com/terms-conditions/ · 2026-12-10 -->
<!-- content: measured · **`jobslinking.py list`, 2026-12-10 07:34:16–07:38:07Z, exit 0: 986 emitted (976 UG, 10 with no country established); 2 300 posts read on 23 pages of 57; set aside: 1 258 past their closing date, 54 with no closing date and older than 60 days, 2 scholarships, 0 tenders, 0 round-ups; 3 306 older posts not read.** Of the 986, 274 state a closing date and 712 state none that the script reads · 2026-12-10 -->
<!-- witness: the API's `X-WP-Total` states 5 606 posts in the two job categories; a run over all 57 pages the same day (07:26:56–07:33:04Z) read 5 606, equal. It is the number of posts ever published and still online, not the number open: the site states no open count · 2026-12-10 -->

**What it is:** a WordPress blog that republishes vacancies in Uganda, one post per role, about 37 a day.
It relays them; it is not the employer. No account and no key are needed to read it.

**The rules:** `robots.txt` has one `*` group, which refuses `/wp-admin/` and nothing else. 2 s between
requests.

**The route:** every page of the site links its read API, `/wp-json/`, in its head. That index declares
`/wp/v2/categories` and `/wp/v2/posts` with their arguments, and neither asks for a key or a token. The
script finds the categories `jobs-in-uganda` (5 508 posts) and `jobs-abroad` (99) by their slug and reads
them together, 100 posts a request, newest first, with their text. These are the posts of `/find-a-job/`
(276 pages of 20) and `/jobs-abroad-for-ugandans/`, so no post is opened one by one.

**Where it stops:** after the first page wholly older than `--max-age` (60 days). The run checks that the
list is in date order, and switches the stop off if it is not. What the stop can miss is an older post
whose closing date is still to come. Measured on 2026-12-10 by reading the whole archive: none. `--full`
reads every page (57 requests, about 6 minutes). `--max-pages N` reads a sample and says so.

**What is emitted:** a post whose closing date, read in its text, is today or later. With no closing date,
only a post at most 60 days old. **712 of the 986 are in that second case: the site does not say that they
are still open.** `closes` is null on them, and `posted` gives the age.

**How the closing date is read:** after words such as «Deadline», «Closing date», «not later than» or
«send your CV by». A date more than 180 days after the posting is not believed: it was the end of a
contract or a slip of the year. Numeric dates are read day first, or month first when only that reading
falls in the 90 days after the posting. When both readings fall there, day first is kept and can be wrong.
`closes_as_written` carries the post's own words. In the archive, 17 recent posts held a date near their
posting that the script does not take as a closing date; about half are start or interview dates, the
others are closing dates worded in a way it does not know.

**What is set aside, and counted:** a post filed under tenders or scholarships, or whose title says so
(«Commonwealth Shared Scholarships» is filed under jobs); people seeking work; spam; and a round-up, that
is a title in the plural with no employer. This title rule found no round-up in the 5 606 posts. «Over 52 Jobs –
Kyankwanzi District Service Commission» is one employer, so one row, and 52 is the field `openings`.
The tender (174), scholarship (65) and blog categories are never requested. Their counts are printed.

**The country** comes from the post, and `country_basis` says from where: its «Location» or «Duty
Station» line, else its title, else, for the `jobs-in-uganda` category only, the category itself. That
last case is an assumption of ours, not a statement of the post. A post that names several countries has
`country` null and `countries_named`. A `jobs-abroad` post that names no place has no country.

**The employer** is read in the title («role – employer», «role (employer)»). `employer_in_text` says
whether the post's own text names it too. False is common and does not prove an error.

**Contacts:** the text is never emitted, only its length. E-mails and telephones are cut from the title,
the employer and the location. A person's name written in a title or a location line would stay.

**Not established:** whether the 12 posts under «Uncategorized» matter. Some are jobs (two from November
2026 have no job category), and they are not read. The 40 posts under «Post» are casino spam in the
titles we saw, and are not read either. A course intake filed under jobs (an academy of Grant Thornton
Uganda) is emitted as the site files it.
