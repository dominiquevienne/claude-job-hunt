# Board adapter — Regione Liguria, annunci di lavoro (`flguest.regione.liguria.it`, Italy): Liguria's public employment service — **355 stated, 355 read and emitted on 2026-12-21 (24 pages of 15)**; adapter `liguria.py` (#2208)

<!-- verified: 2026-12-21 -->

<!-- hosts: flguest.regione.liguria.it, formazionelavoro.regione.liguria.it -->
<!-- script: liguria.py -->
<!-- countries: IT -->
<!-- terms-read: unreadable · https://www.regione.liguria.it/note-legali.html · 2026-12-18 -->
<!-- terms-scope: owner · Q79 · 2026-12-21 -->
<!-- content: measured · **`liguria.py jobs`, 2026-12-21 07:42:06–07:42:52Z, exit 0, under Claude-User: 24 of 24 pages of the list's own request, 355 distinct advert codes against the answer's `totalCount: 355`; 355 emitted (closing dates 2026-12-21 to 2027-01-17), 0 past their closing date, 0 undated, 0 not «Pubblicato»; 15 traineeships, 31 for Law 68/99 categories (29 + 2 art. 18) and 14 abroad («EX»), kept and labelled.** No e-mail and no telephone in the records · 2026-12-21 -->
<!-- witness: the answer's own `totalCount: 355` against 355 distinct codes read · 2026-12-21 -->
<!-- route: http · 355 · 2026-12-21 -->
<!-- witness-before: the tab of 2026-12-18 read «di 371» against 371 cards · 2026-12-18 -->

**The terms were not read**, on two dates. The list's footer links its «note legali» to `www.regione.liguria.it/note-legali.html`, and that host's `robots.txt` reads `User-agent: *` / `Disallow: /`. A `Disallow` we have read binds every route, a tab included, so the page was not opened:
- **2026-12-10:** the terms host closes its `robots.txt` to everyone; not read.
- **2026-12-18:** `robots.txt` read again at 07:00:40Z by `bin/fetch-body.py`, still `Disallow: /` for every agent; `/note-legali.html` not requested.

**The adapter ships with the terms unread (owner, 2026-12-21, Q79: «oui»).** `/note-legali.html` stays unread because `www.regione.liguria.it/robots.txt` is `Disallow: /`, which we honour. The list's own host, `flguest.regione.liguria.it`, answers 404 to `robots.txt` (2026-12-18 07:00:12Z, again 2026-12-21 07:41:09Z), so it sets no rules. Read the terms the day their host lets us.

## The route: the list's own request, replayed

Over plain HTTP the page is an empty shell; in a tab its list sends one public GET, with no key, no token and no session
(read in the tab's network view on 2026-12-19, #2208). Q60 (owner, 2026-12-14) lets such a request be replayed once
observed. `liguria.py` sends that request with the page's own parameters and nothing else:

```
liguria.py jobs [--limit N]
# GET /services/api/DomandeLavoro?dataByOption=all&idProgramma=5&pageNumber=N&pageSize=15&stato=3
```

- **Every page the answer names is read**, 2 s apart, and the distinct advert codes are set against its `totalCount`.
  A gap exits 6.
- **Only adverts «Pubblicato» whose own `dataScadenza` is today or later are emitted**; the others are counted.
- **Kept and labelled:** traineeships (a title opening on «Tirocin…»), Law 68/99 protected categories, posts abroad
  («EX», `country` null). De-duplication is on the advert's code, never on the text.
- **Never emitted:** the free text (`descrizione`, counted), the contact (`contattoPresaInCarico`,
  `riferimentoAzienda`), the tokens. An advert has no address of its own: `url` is the list's.

**What it is:** The regional employment service of Liguria, in no card and no issue before #2208.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10 and 2026-12-18, the guard on each path first. **Over plain HTTP the page is an empty shell** (8 102 bytes of script tags, 2026-12-18).

## Fallback: what a session does, from a tab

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
