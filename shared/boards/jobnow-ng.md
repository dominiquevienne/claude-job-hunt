# Board adapter — Jobnow.ng (`jobnow.ng`, Nigeria): shipped as `jobnow_ng.py` — **a WordPress job blog; one single-employer post is one row, round-ups that mix employers are counted apart and never emitted; an employer named by the title alone is not believed — 1 list page gave 60**

<!-- verified: 2026-12-09 -->

<!-- hosts: jobnow.ng -->
<!-- script: jobnow_ng.py -->
<!-- countries: NG -->
<!-- terms-read: personal-use · https://jobnow.ng/terms-conditions/ · 2026-12-10 -->
<!-- content: measured · **`jobnow_ng.py list` (default sample), 2026-12-09 21:21:29–21:23:12Z, exit 0: feed 10 items with their text; 1 list page of 210; 50 posts opened, 0 unread; 63 distinct posts: 60 single posts emitted, 3 round-ups set aside, 0 past their closing date, 1 employer disagreement printed (227309).** Of the 60, 43 state a closing date and 17 say «Not Specified»; all were posted on 2026-12-09 · 2026-12-09 -->
<!-- witness: none — the blog states no total; its pager names 210 pages of about 60 posts, of every age · 2026-12-09 -->

**What it is:** a WordPress blog that republishes Nigerian vacancies, one post per role, dozens a day. It
relays them; it is not the employer.

**The rules:** `robots.txt` names ClaudeBot and refuses it. Claude-User is not named and falls under `*`,
which allows `/`, `/feed/`, `/page/N/` and the posts. We present ourselves as Claude-User. 2 s between
requests.

**The route:** the declared feed holds 10 items with their whole text. The list `/` and its written pages
`/page/N/` show about 60 posts each, newest first, with the date and the tags but no deadline. So each
single post is opened once for its «Application Closing Date», unless the feed already gave its text.
That is about 60 requests a page: **the default reads a declared sample of 1 list page**, `--max-pages N`
reads more, and `--full` walks until a page is wholly older than `--max-age`.

**A round-up is an index, not a vacancy.** «470+ Active Customer Service, Receptionist & Call Centre
Vacancies – December Week 1» mixes employers. It is told by its title (a count or a «Week N», with
«vacancies» or «jobs», and no «at ‹employer›»), counted, never opened and never emitted. The run prints
«single posts emitted N · round-ups set aside M». «(35 Openings)» on a single post is the field
`openings`, never a multiplier.

**The title can name the wrong employer.** Post 227309 is titled «Customer Service Representative at
Linkway Electronics Limited»; its tags and its text are CashXpress Nigeria Limited's, for a «Collection
Specialist». So the title's employer is kept only when a tag or the post's text names it. Otherwise
`employer` is null, `employer_in_title`, `tags` and `job_title_in_post` carry both versions,
`employer_conflict` is true, and the run names the post. Nothing is resolved silently.

**What is emitted:** a post whose closing date is today or later. With «Not Specified», only a post at
most `--max-age` days old (60 by default, strict); the others are counted. **The record:** id, title,
URL, employer (both readings), tags, the post's own «Job Title» and «Location» lines, `openings`,
`posted`, `closes` and the closing date as written. The post's text and the e-mail addresses in it are
never emitted: a user opens the URL to apply.

**Not established:** how many of the 210 pages hold open posts — `--full` was not run.
