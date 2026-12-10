# Board adapter — Ewdifh, أي وظيفة (`www.ewdifh.com`, Saudi Arabia): shipped as `ewdifh.py` — **announcements of public, military and company jobs, sorted from the admissions, courses and training programmes of the same lists; 91 job notices emitted, 41 left uncertain and named; the `validThrough` of its pages is made up**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.ewdifh.com -->
<!-- script: ewdifh.py -->
<!-- countries: SA -->
<!-- terms-read: personal-use · https://www.ewdifh.com/terms-and-conditions · 2026-12-10 -->
<!-- content: measured · **`ewdifh.py list` (default, 60 days), 2026-12-10 07:38:00–07:42:57Z, exit 0: 38 list pages, 262 notices of the window; 73 «others», 21 courses, 15 training programmes and 2 lists of results set aside, 41 uncertain; 111 opened, 0 unread: 91 emitted, 15 past their closing date, 4 with no closing date and older than 60 days, 1 moved to uncertain by its first paragraph** · 2026-12-10 -->
<!-- witness: the site states no total; its own whole list, `/category/all-jobs`, is the check: every notice of its window was in exactly one category list · 2026-12-10 -->

**What it is:** a site that announces Saudi job openings, about 260 notices in 60 days. It relays them; it is not the employer.
Each notice sends the reader to the employer's own page.

**The rules:** `robots.txt` is one group, `*`, `Allow: /`, and a declared sitemap. We present ourselves as Claude-User. 2 s between requests.

**The route:** `/category/all-jobs` is the whole list, newest first, 20 cards a page, the next page written in the page.
A card gives a title, an organisation and an age in words, no category. Each category has its own list in the same form.
The run reads `all-jobs` first, then the seven categories, down to the window (38 pages), then opens each job notice once.
A notice of `all-jobs` found in no category is named, and the run exits 6.

**How jobs are told from admissions and courses**, in this order:

1. **The site's own category.** Courses (`free-online-courses`), admission results (`admission-results`) and «others»
   (`general-news`, which holds the university admissions and the cooperative training) are set aside. One whose title
   names a post («تعلن وظيفة إدارية», 86350) is uncertain.
2. **The title, inside the job categories** (civil, military, company, public), because the site files programmes there too:
   - lists of results or of accepted names: set aside;
   - training or study «ending in» or «starting with» a hire (بالتوظيف), and job fairs: **uncertain**;
   - «تمهير», the State's traineeship: training;
   - a title that names a post (وظيفة, وظائف, وظيفية) or a military rank: **job**;
   - training, admission, course, diploma, camp: training. «لحملة الدبلوم», for holders of a diploma, is a requirement and does not count;
   - a title that names none of these («برنامج مصرفيي المستقبل», a university's «فرص تدريسية»): **uncertain**.
3. **The first paragraph of a job notice.** When it says the post starts with training, the notice becomes uncertain:
   86372 announces «320 وظيفة» and describes 20 months of training first.

**Uncertain is counted, printed by id and not emitted** (41 on 2026-12-10). Many are real ways into a job: graduate
programmes, paid training with a contract. `--with-uncertain` opens them and emits them with `kind: "uncertain"`.

**The closing date:** only the one the notice writes after «وينتهي». **The `JobPosting`'s `validThrough` is the posting date plus
13 days on 142 notices out of 142, so it is never read.** Most job notices write no closing date (88 of the 91), so
the 60-day window on the posting date applies. Some write the Hijri date alone: `closes` is then null,
`closes_as_written` carries it, and the notice is closed only when a calculated calendar puts that day more than two days back.

**Also fillers, not read:** the salary of 0 to 0, the address «SA» in every field, «Full-time» on 142 of 142.

**The record:** id, title, URL, organisation, category, `kind`, `positions` (the number the title writes; «أكثر من 80» gives 80;
one notice is one row whatever the number), `places` (the notice's own list, absent from about a third), posting date, closing date.
The text, the application link and any contact are never emitted: a user opens the URL.

**Limits:** a notice older than 60 days is not seen even if its closing date is still ahead; `--max-age` reaches further.
`/category/government-jobs` repeats `civil-jobs`, and is not read. The newest notice of `/category/public-jobs` was seven months old.
**Not established:** whether an employer is still recruiting on a notice that writes no closing date.
