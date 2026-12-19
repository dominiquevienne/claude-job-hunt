# Board adapter — CSZ, zapošljavanje u državnoj službi (`selekcija.gov.hr`, Croatia): the State civil service's recruitment portal — **`cszhr.py` replays the list call the page sends itself (Q60): 403 open competitions read on 2026-12-19, every one against the call's own total**

<!-- verified: 2026-12-19 -->

<!-- hosts: selekcija.gov.hr -->
<!-- script: cszhr.py -->
<!-- countries: HR -->
<!-- terms-read: no-clause · https://selekcija.gov.hr/opci-uvjeti-koristenja · 2026-12-11 -->
<!-- content: measured · **the call the page sends (tab, 16:43Z): `GET /MPUCSZ_Backend_Prod/Rest/Natjecaji/ObjavljeniNatjecajiList/RecordsAndTotalCount` with the page's own filter (applications open, public competitions), sort and `top=30`; no key, no token, no session. Replayed by our declared client: 200, `TotalCount: 403` (16:44:26Z). Live run 16:46:16–16:46:43Z: 14 pages, 403 distinct read, 403 emitted, exit 0; last days 2026-12-19 to 2027-01-02** · 2026-12-19 -->
<!-- content: measured · **one tab, 2026-12-10 about 21:00Z: `/natjecaji/objavljeni-natjecaji` shows «1 - 30 od 213 zapisa», 30 competitions a page, each with its posting day and its last day; one opened. Plain HTTP gets an empty shell (1 536 B)** · 2026-12-10 -->
<!-- witness: the call's own `TotalCount` (403), and the run read 403 distinct · 2026-12-19 -->
<!-- route: http · 403 · 2026-12-19 -->

**What it is:** the central recruitment system of Croatia's civil service, run by the ministry of justice, administration
and digital transformation, and linked by gov.hr. Ministries, courts, prosecutors, prisons, agencies.

**The rules:** the address of `robots.txt` serves the same empty shell, so no rule could be read. That is an absence of
rules, and the guard says it is not certain.

**The terms:** <https://selekcija.gov.hr/opci-uvjeti-koristenja>, read whole in a tab on 2026-12-11 at 05:54Z: no
clause on automated reading, copying or the reuse of the content. Their «Korisnik» is a person with an account; article 5 says that some of
the site can be viewed without signing in.

## What a session does, from a tab

1. Open `https://selekcija.gov.hr/natjecaji/objavljeni-natjecaji`. No sign-in is needed and no challenge was shown.
2. Read the cards as the page prints them, 30 a page, then turn the page with the pager at the bottom. **Set what was
   read against the page's own «od N zapisa».** Only the first page was read on the day of the measure.
3. Each card prints: the number and name of the post, «Šifra javnog natječaja», «Datum objave» (posting), the State body,
   the place, «Stupanj stručne spreme» (level of education) and «Rok za prijavu» (last day to apply), then a state such as
   «Prijave u tijeku» (open).
4. **The address of a competition is its number with hyphens:** `4817/N/26/3421` is at
   `/natjecaji/objavljeni-natjecaji/4817-N-26-3421`. The number is the id to record.
5. Keep only what has not passed its last day. `N` in the number was an open-ended post in the one opened («na neodređeno
   vrijeme»); `O` was not opened, so say «not read» rather than guess.

**Filters on the page:** body, post, place, level of education, status, dates.

## The HTTP route (2026-12-19, #2251, Q60)

The owner decided on 2026-12-14 (Q60) that a public request the page sends itself, with no key and no sign-in, may be
replayed over HTTP. **The list page sends one GET**, read in the tab's network view on 2026-12-19 at 16:43Z:
`/MPUCSZ_Backend_Prod/Rest/Natjecaji/ObjavljeniNatjecajiList/RecordsAndTotalCount?filters=…&sort=…&top=30`, then
`&skip=30, 60 …` for the later pages. The filter is the page's own, in its lazy chunk `635.<hash>.js`: `StatusID` equal to
«Prijave u tijeku» (applications open) and `VrstaNatjecajaID` equal to «Javni natječaj». The sort is
`VrijemeObjaveNatjecaja desc`.

**No key, token or session.** The bundle's interceptors were read on 2026-12-19. `withCredentials` sends cookies, and an
anonymous visitor has none (`/api/UserInfo/info` answers 401). Angular's XSRF interceptor skips GET. No `Authorization`
header is set, and no header is taken from the bundle.

`cszhr.py list` walks the pages 2 s apart (no `Crawl-delay` is written, so the 2 s are ours) and compares the distinct
rows with the call's `TotalCount`. It emits a row unless its `RokZaPrijavuISO8601` is before today at UTC+1. The rows
carry no contact, and no advert page is opened. Each record's address is the page's own:
`/natjecaji/objavljeni-natjecaji/<number, / → ->`.

**On 2026-12-10 the tab showed 213; on 2026-12-19 the call stated 403**, with the same filter. These are two days of an
open list, not two readings of one figure.

**Also on the site, not read:** «Interni oglasi», open to people already in the civil service, and «Javni pozivi», calls
to join a pool of candidates and not vacancies: never count either one with the competitions.

**Never:** «Prijava» (signing in), an application, a profile, a contact printed in a competition.

**Ticket:** #2251.
