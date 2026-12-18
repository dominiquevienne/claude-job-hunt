# Board adapter — Just Join IT (`justjoin.it`, Poland): shipped as `justjoinit.py` — **9 990 offers emitted over the 200 pages the list serves; the site states 20 776**, and page 201 does not exist

<!-- verified: 2026-12-10 -->

<!-- hosts: justjoin.it -->
<!-- script: justjoinit.py -->
<!-- countries: PL -->
<!-- terms-read: forbids-automation · https://justjoin.it/terms-and-privacy-policies · 2026-12-18 -->
<!-- terms: forbids-automation · § 11.3 · 2026-12-18 -->
<!-- content: measured · **`justjoinit.py list`, 2026-12-10 07:26:08–07:32:47Z, exit 0: 9 990 emitted from 9 990 distinct offers, naming 18 064 city URLs, on 200 pages read, 0 unread; the site states 20 776; 0 closed, 10 repeats, 754 without an established country.** · 2026-12-10 -->
<!-- witness: the list's own heading («20777 job offers» at 07:16Z, 20 776 at 07:26Z), which the walk cannot reach; the site's sitemap of active offers held 11 164 addresses at 07:17Z · 2026-12-10 -->

**What it is:** a Polish job board for IT. Most offers are in Poland. Some are abroad (Lisbon,
London, Pune, Berlin).

**The rules:** one `*` group, read 2026-12-10. It disallows `/api/`, `/profile`, `/pdf/` and a few
others. The list and its `?page=N` are allowed. No `Crawl-delay`; the adapter waits 2 s between
requests.

**The route:** `/job-offers/all-locations?page=N`, 50 offers a page. The offers are read from the
data the served page itself carries, and checked against the card links on the same page. No
request goes to the site's data address and no advert page is opened. A full walk takes about
7 minutes.

**The ceiling — a full walk is not the whole board.** The pager links page 200 and nothing after,
page 200 is a full page of 50, and page 201 answers HTTP 404 (2026-12-10 07:16Z). So the list
serves at most 10 000 offers. The list is sorted by the site's refresh slot, so what is missing is
what was refreshed longest ago.

How much is missing depends on what is counted. The sitemap of active offers held 11 164
addresses; a walk made at 07:18–07:25Z met 9 972 of them, so **1 192 active offers were out of
reach**. The heading's 20 777 is nearer to the count of city addresses (that walk's offers named
18 042) than to the count of offers. That reading is an inference: the site does not say what it
counts.

**The record** comes from the list: title, employer, place, locations, workplace, level, working
time, contract types, salary, skills, `posted`, `closes`.

- **Several cities.** An offer shown as «Kraków, +2 Locations» is one record; `locations` names each
  city with the address the site gives it. In the 07:18Z walk, none of those 8 064 other
  addresses was linked by the list or held in the sitemap. An offer the employer files once per city (EPAM Systems) is linked
  once per city, and each is a record.
- **`posted`** is the site's `lastPublishedAt`. Its `publishedAt` is the refresh slot, not a posting
  date, and was seen three hours in the future.
- **`closes`** is the end the offer's data states. The card may show a shorter countdown: one
  showed «20d left» with an end 80 days away. An offer can therefore be old and open: 1 800 of the
  9 990 were posted before 2026-10-11.
- **`salary`** is in the currency the employer wrote. It is empty on 58 % of the offers, where the
  card says «Undisclosed Salary».
- **`country`** is `PL` when the place is «Polska» / «Poland», or when every city named is in the
  script's table of Polish names and the coordinates fall in Poland. The list has no country
  field, so the others (foreign cities, small Polish towns) have none: 754 of 9 990.

Checked on the 10 000 cards of the 07:18Z walk: title, employer, place, number of cities and
presence of a salary all equal what the card shows.

**Not carried:** the description (the list has none), the street, the coordinates, the logo, and
the employer's consent and information clauses. **What can still slip through:** a title is the
employer's own text. «Talent pool» offers are emitted as the board publishes them.

## Refused in writing by the publisher

The just join it regulamin, § 11.3, refuse automated access:

> «In particular, no one may automatically extract any data from the Website without our express written consent.»

<https://justjoin.it/terms-and-privacy-policies>, read 2026-12-18. PDF printed by the owner from this address on 2026-12-18 and read locally (#2273, Q68); no request was sent.

Scope: the same paragraph calls any use of the site's content without express written consent a breach of copyright and of the database right, with civil and criminal liability; the Polish text says the same («Zakazane jest w szczególności automatyczne pobieranie przez kogokolwiek bez wyraźnej pisemnej zgody Usługodawcy danych zawartych w Serwisie»); no sum is set and no clause speaks of artificial intelligence; Regulamin of 2026-11-04, downloaded by the owner on 2026-12-18.

**Off by default.** Until the user writes `boards.justjoinit.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `justjoinit.py` sends nothing to this host, not even for `robots.txt`, and the scan report names the board as not read, with the clause. With the line it reads as before, in the user's name. The refusal stands either way.
