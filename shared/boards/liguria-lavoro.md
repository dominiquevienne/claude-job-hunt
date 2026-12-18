# Board adapter — Regione Liguria, annunci di lavoro (`flguest.regione.liguria.it`, Italy): Liguria's public employment service — **371 stated, 371 read in a real tab on 2026-12-18 (25 pages of 15); `route: browser`, no script**

<!-- verified: 2026-12-18 -->

<!-- hosts: flguest.regione.liguria.it, formazionelavoro.regione.liguria.it -->
<!-- script: none -->
<!-- countries: IT -->
<!-- terms-read: unreadable · https://www.regione.liguria.it/note-legali.html · 2026-12-18 -->
<!-- content: measured · **one real tab, 2026-12-18 07:01:03–07:01:34Z: `/public/indexannunci` turned by its own «next» button from «1 - 15 di 371» to «361 - 371 di 371»: 371 cards, 371 distinct advert codes, all «Pubblicato»; none past its closing date (closing dates 2026-12-18 to 2027-01-16); 13 traineeships and 30 Law 68/99 notices, counted apart; 351 in the four Ligurian provinces, 14 abroad («EX»), 6 elsewhere in Italy** · 2026-12-18 -->
<!-- witness: the site's own «di 371»; 371 distinct cards read, equal · 2026-12-18 -->
<!-- route: browser · 371 · 2026-12-18 -->

**The terms were not read**, on two dates. The list's footer links its «note legali» to `www.regione.liguria.it/note-legali.html`, and that host's `robots.txt` reads `User-agent: *` / `Disallow: /`. A `Disallow` we have read binds every route, a tab included, so the page was not opened:
- **2026-12-10:** the terms host closes its `robots.txt` to everyone; not read.
- **2026-12-18:** `robots.txt` read again at 07:00:40Z by `bin/fetch-body.py`, still `Disallow: /` for every agent; `/note-legali.html` not requested.

**Work goes on, by the pilot's rule of 2026-12-12 (#2207, applied to #2208):** «not read» is not «forbidden». The list's own host, `flguest.regione.liguria.it`, answers 404 to `robots.txt` (2026-12-18 07:00:12Z), so it sets no rules. The route stays a tab: never a script, never a replay of the page's partial requests (#1936). Read the terms the day their host lets us.

**What it is:** The regional employment service of Liguria, in no card and no issue before #2208.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10 and 2026-12-18, the guard on each path first. **Over plain HTTP the page is an empty shell** (8 102 bytes of script tags, 2026-12-18).

## What a session does, from a tab

1. Open `https://flguest.regione.liguria.it/public/indexannunci`. It lands on `/public/#/dashboard/annunci`. No sign-in, no challenge (2026-12-18). The list states «1 - 15 di N».
2. «Ricerca Avanzata» narrows the list when only part of the region is wanted.
3. Read each card:
   - the title;
   - two dates, opening and closing («17/12/26 - 16/01/27»): **judge by the second**;
   - the employer, the place «TOWN (XX)», the number of posts, the schooling.
   A card has no address of its own: «APRI LA SCHEDA» opens a side panel. Each advert carries a code of its own in the page's data, and that code is what tells two cards apart. **Cards look alike** (same title, same place, one pair on 2026-12-18): never de-duplicate on the text.
4. Turn the page with the list's own «next» arrow and wait until «a - b di N» changes. **Set what was read against N.**
5. **Count apart, and keep:** traineeships («Tirocinio…», 13 of 371) and Law 68/99 notices for protected categories (30 of 371) are real openings, so say which they are. «EX» marks a post abroad (14), and a few posts sit in other Italian provinces (MS, ME, MI, LU: 6). No «Decreto Flussi» and no pool call («elenco», «avviso pubblico») were listed on 2026-12-18.
6. Drop any card whose closing date has passed. None had on 2026-12-18; the oldest opening date listed was 2026-01-26.

**Traps:**
- **Over plain HTTP the page is an empty shell.**
- The two dates on the card are the opening and the closing: judge by the second.
- Cards look alike: de-duplicate on the advert's code, never on the text.
- The terms live on another host, whose rules close it: no route reads them.

**Ticket:** #2208 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
