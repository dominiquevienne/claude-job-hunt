# Board adapter — Dreamjob.ma (`www.dreamjob.ma`, Morocco): an editorial jobs site — **200 notices of the last 30 days read in a real tab on 2026-12-18 (Casablanca list, 10 pages of 20); `route: browser`, no script**

<!-- verified: 2026-12-18 -->

<!-- hosts: www.dreamjob.ma -->
<!-- script: none -->
<!-- countries: MA -->
<!-- terms-read: personal-use · https://www.dreamjob.ma/privacy-policy/ · 2026-12-18 -->
<!-- content: measured · **one real tab, 2026-12-18 07:07–07:09Z: `/emploi/casablanca/` turned by its own «Suivant» link, pages 1 to 11, stopped at page 11, whose 20 cards all predate 2026-11-18: 200 notices dated 2026-11-27 to 2026-12-17, 200 distinct addresses; 163 jobs, 13 public competitions, 17 internships, 4 recruitment days and 3 lists of candidates called to exams, the last three counted apart; no challenge on any page** · 2026-12-18 -->
<!-- witness: none: the list states no total, only a pager to 554 pages, an archive; 30 days read, 200 of 200 in that window · 2026-12-18 -->
<!-- route: browser · 200 · 2026-12-18 -->

**Terms read**, 2026-12-18 07:06Z, in a tab. The only legal link on the site, «Privacy Policy», opens a page that says it holds «les mentions légales, les conditions d'utilisation et la politique de confidentialité». Its § 8 «Propriété intellectuelle» allows reproducing pages **«uniquement pour un usage strictement personnel, privé et non commercial»**; any other reproduction or diffusion needs written leave. Nothing names robots, automated access or AI, and no penalty is set. One person's own search, nothing republished: `personal-use` (`shared/reading-terms.md`). *The card's «none-found» of 2026-12-10 had missed that the privacy page holds the terms.*

**`robots.txt`**, read 2026-12-18 07:06:22Z: `*` closes `/wp-admin/`, `/?s=` and `/wp-json/wp/v2/` only; the list and its pages are allowed. **Over plain HTTP our client was refused from page 2 on (2026-12-10, 403)**, so the route is a tab, under Q40: a tab that shows no challenge is used; one that shows a challenge is closed without a click.

**What it is:** A Moroccan site that writes up recruitments and public competitions, in no card and no issue before #2216.

## What a session does, from a tab

1. Open a city or category list from the site's menu, e.g. `https://www.dreamjob.ma/emploi/casablanca/`. No sign-in, no challenge (2026-12-18).
2. Read the **main column** only (`.jnews_category_content_wrapper .jeg_postblock_25 article`): 20 cards a page. The 17 cards of the right-hand sidebar repeat recent notices from every city; never count them.
3. For each card: the title (`h3.jeg_post_title a`), its address, and the date (`.jeg_meta_date`, `DD/MM/YYYY`). The date is the **publication** date.
4. Turn with the site's own «Suivant» (`a.page_nav.next`), a few seconds apart, and **stop at the first page whose cards are all older than the window wanted**. On 2026-12-18 30 days took 10 pages. Dates are not continuous: page 10 ended at 2026-11-27 and page 11 began at 2026-11-09.
5. **Count apart:**
   - the first path segment says the kind: `emploi` (163 of 200), `emploi-public` and `alwadifa` (public competitions, 13), `stage` (internships; with titles naming «stagiaires» or «PFE», 17), `journees-de-recrutement` (recruitment days, events rather than vacancies, 4);
   - «Liste des convoqués …» are lists of candidates called to an exam, not vacancies (3).
6. **One notice covers several posts** (titles with a number of posts: 101 of 200, «1615 opérateurs» in one). The number is a field of the notice, never a count of notices.
7. **The closing date is in the article's prose only**: no `JobPosting`, no `validThrough`. The competition opened on 2026-12-18 read «Le dernier délai pour postuler est fixé au 31 décembre 2026». Open the article when the closing day matters.

**Traps:**
- **A challenge may show one day: then stop, click nothing.**
- **One article covers several posts** (686 for one ministry on 2026-12-10).
- The sidebar repeats cards: read the main column only.
- Internships, recruitment days and exam lists are mixed in: count them apart.
- **«CVthèque» is never opened.**

**Ticket:** #2216 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
