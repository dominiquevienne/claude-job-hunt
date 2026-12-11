# Board adapter — CSZ, zapošljavanje u državnoj službi (`selekcija.gov.hr`, Croatia): the State civil service's recruitment portal — **213 open competitions stated, read in a browser tab with no sign-in; `route: browser`, no script**

<!-- verified: 2026-12-10 -->

<!-- hosts: selekcija.gov.hr -->
<!-- script: none -->
<!-- countries: HR -->
<!-- terms-read: no-clause · https://selekcija.gov.hr/opci-uvjeti-koristenja · 2026-12-11 -->
<!-- content: measured · **one tab, 2026-12-10 about 21:00Z: `/natjecaji/objavljeni-natjecaji` shows «1 - 30 od 213 zapisa», 30 competitions a page, each with its posting day and its last day; one opened. Plain HTTP gets an empty shell (1 536 B)** · 2026-12-10 -->
<!-- witness: the page's own «1 - 30 od 213 zapisa»; only the first page was read · 2026-12-10 -->
<!-- route: browser · 213 · 2026-12-10 -->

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

**Read what the page shows, and nothing behind it.** The page gets its list from a service of its own. **No request was
sent to that service by this project outside the page**, and no script is shipped for it.

**Also on the site, not read:** «Interni oglasi», open to people already in the civil service, and «Javni pozivi», calls
to join a pool of candidates and not vacancies: never count either one with the competitions.

**Never:** «Prijava» (signing in), an application, a profile, a contact printed in a competition.

**Ticket:** #2251.
