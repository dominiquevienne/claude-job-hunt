# Board adapter — AfriCareers (`africareers.net`, Uganda, Kenya, Rwanda, Tanzania): shipped as `africareers.py` — **each advert's own `JobPosting` gives the country; «100 active positions» is one page, the sitemap lists 1 914 adverts; a Nairobi advert marked «UG» is printed as a disagreement, never corrected**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.africareers.net, africareers.net -->
<!-- script: africareers.py -->
<!-- countries: UG KE RW TZ -->
<!-- terms-read: no-clause · https://www.africareers.net/terms-of-use · 2026-12-10 -->
<!-- content: measured · **`africareers.py list` (default sample), 2026-12-10 07:29:21–07:42:26Z, exit 0: 377 adverts linked by 11 lists, of 1 914 in the sitemap; 358 adverts emitted — KE 100, RW 100, UG 100, TZ 58; 8 set aside with no closing date and older than 60 days, 11 pages with no `JobPosting`, 0 past their closing date, 0 unread, 0 country disagreements.** Every emitted advert states a closing date · 2026-12-10 -->
<!-- witness: each list's own «N active positions», printed beside the adverts it links; and the 1 914 adverts of `sitemap-jobs-1.xml` (1 000) and `sitemap-jobs-2.xml` (914), read 07:21Z · 2026-12-10 -->

**What it is:** a job board run by Korvian Consult, mostly for Uganda, Kenya and Rwanda. It republishes
employers' vacancies. There is no host per country: the country is a field of each advert.

**The rules:** `robots.txt` has one group, `*`. It refuses `/api/`, `/Admin`, `/Employer`, `/account`,
`/profile`, `/applications` and `/apply`, and allows the rest. It declares the sitemap. 2 s between
requests.

**«100 active positions» is a window.** The home page says it, and the pages of Uganda, Kenya and Rwanda
say the same 100, each with other adverts. These four pages carry a «Load More Jobs» button; Tanzania (64)
and South Africa (13) do not, so their number is their whole count. South Sudan, Ghana, Lesotho, Namibia
and the Netherlands state 0. The button writes no address, so it is not followed.

**The route.** `list` reads the home page and every `/country/jobs-in-…` page the sitemap declares, then each
advert they link, once: about 13 minutes. **This is a sample of the sitemap, and the run says so.** `--full`
reads every advert of `sitemap-jobs-N.xml`: 1 914 requests, a little over one hour, not run for this card.
`/latestjobsinuganda` answers 404: on the page it is the name of a Telegram channel. `sitemap-legacy.xml`
(33 033 addresses of the old site) is never read. Neither are `tenders.africareers.net`,
`cvbuilder.africareers.net` and the `/jobseeker…` pages.

**The country** is the advert's `addressCountry`. When the title or the town names another country, or when
the country page that linked the advert is another country's, `country_disagreement` says so and the run
names the advert. The stated country is emitted as written. Example, read on 2026-12-10: a Zetech University
post says «UG» with the town «Nairobi». Only a short list of large towns is known, so a small town proves
nothing. An employer named after another country («Pesapal Uganda» hiring in Nairobi) is not a disagreement.

**What is emitted:** an advert whose `validThrough` is today or later. With no `validThrough`, only one posted
at most `--max-age` days ago (60 by default); the others are counted. Set apart and counted: calls for
proposals and tenders, scholarships, «seeking a job» posts, adult adverts. A page with no `JobPosting` is
counted: the two read by hand have the employer «Unknown», for South Africa.

**The record:** id, title, employer, country, town, employment type, posted, closes, `openings` (a number
written in the title, never a multiplier), and the length of the description, never its text. An e-mail or a
telephone in the title, the employer or the town is withheld. A person's name in a title would still go out:
the titles were not checked one by one. The site fills the town badly at times («and quantity», «s»): it is emitted as written.

**Not established:** the count per country beyond the sample; whether the sitemap holds every open advert (of
40 drawn from it at a regular step on 2026-12-10, 39 carried a `JobPosting`, 38 with a closing date still to
come). That Zetech advert is one of those 40 and is outside the default sample, whose run printed 0 disagreements.
