# Board adapter — PerúTrabajos (`www.perutrabajos.com`, Peru): shipped as `perutrabajos.py` — **public-sector calls; one profile of a call is one row, and the number of posts is a field — 2 041 profiles from 246 calls**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.perutrabajos.com -->
<!-- script: perutrabajos.py -->
<!-- countries: PE -->
<!-- terms-read: none-found · https://www.perutrabajos.com/ · 2026-12-10 -->
<!-- content: measured · **`perutrabajos.py list`, 2026-12-10 07:25:58–07:34:14Z, exit 0: the home page lists 247 calls, 247 opened, 0 unread; 2 373 open blocks read, 332 of them identical to another of the same call and folded, so 2 041 profiles emitted from 246 calls; 7 blocks past their date set aside; 3 298 positions declared; 8 profiles take the call's date, none is without one.** Null: academic profile 11, salary 40, place in the post 43. Closing dates 2026-12-10 to 2027-01-08. No e-mail address and no phone number in the records · 2026-12-10 -->
<!-- witness: none — the board states no total; the 247 calls are those its home page lists, the only list it writes · 2026-12-10 -->

**What it is:** a private site that republishes calls for applications, mostly by Peruvian public
bodies (ministries, municipalities, universities, health networks), some for internships
(«practicantes»).

**The rules:** `robots.txt` has one group, `*`, which refuses only `/institucion-organizaciones/`. We
present ourselves as Claude-User. 2 s between requests.

**The route:** the home page lists the calls, and it is the only list the site writes: no pager, no feed,
no `Sitemap:` line. The institution pages are a directory and the one read listed no call (#2022). The
call ids have gaps, unexplained; no id is ever composed. So the run says «the N calls the home page
lists», never «the board». Each call is opened once: about 250 requests, 8 minutes.

**One row is one profile, not one call and not one post.** A call holds one block per post, each with its
own page, title, salary and closing date, and a call can hold hundreds (358 blocks on call 79799, a
university hiring teaching assistants). What tells two blocks apart is often only the «Nivel
Académico», so it is emitted as `academic_profile`. Blocks of one call with the same title, place, salary,
academic profile and closing date are folded into one row: `identical_posts` says how many there were,
and `positions` adds up what they declare. «Plazas disponibles: N» is a field, never a multiplier. **The run
line prints the calls, the profiles and the blocks.**

**What is emitted:** a profile whose own closing date is today or later, in Lima. Two templates write it:
«Esta oferta finaliza el: 23 de diciembre del 2026», or «Plazo para postular: El 07, 10 y 11 de
diciembre de 2026», whose last day counts. When a post writes none, the date of the call's card stands,
and `closes_from` says `call`.

**The record:** id, call id, both URLs, title, employer (the body), place, place in the post, academic
profile, positions, identical posts, salary as shown, closing date and the text it was read from. The
requirements, the «¿Cómo postular?» text, the attachments, the WhatsApp channel and `/publicar` are
never emitted or asked: a user opens the URL to apply.
