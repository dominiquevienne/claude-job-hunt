# Board adapter — KirkkoRekry (`kirkkorekry.fi`, Finland): the Lutheran Church's recruitment site, read by `kuntarekry.py --host kirkkorekry` — **54 postings counted by the site, 54 read over 5 pages, 46 emitted, 8 open applications counted apart**

<!-- verified: 2026-12-10 -->

<!-- hosts: kirkkorekry.fi -->
<!-- script: kuntarekry.py -->
<!-- countries: FI -->
<!-- terms-read: none-found · https://kirkkorekry.fi/fi/tietoa-sivustosta/ · 2026-12-10 -->
<!-- content: measured · **`kuntarekry.py search --host kirkkorekry`, 2026-12-10 13:24:10–13:24:21Z, exit 0: 54 postings read over 5 pages of 5 against the site's count of 54, 46 emitted, 8 open applications set apart, 0 closed, 0 page unread.** Earlier measurement (ab, 07:21–07:22Z): 50 ids on the same 5 pages · 2026-12-10 -->
<!-- witness: the site's own counter, `?view=count&format=json`, «{"count":54}», reached exactly · 2026-12-10 -->

**No terms of use found**, 2026-12-10 at 18:24Z: The page «tietoa sivustosta» speaks of cookies and of the site’s RSS feeds; no terms of use are linked.

**What it is:** the job site of the parishes of the Evangelical Lutheran Church of Finland, on the same
template as `kuntarekry.md` and `valtiolle.md`. The route, the pager and the counter are described in
`kuntarekry.md`.

**The rules:** `robots.txt` (116 bytes, read whole) is `*` `Allow: /` with two sitemaps, no comment and
no Crawl-delay; 2 s between requests is ours. The site links no terms of use. Its page «Tietoa
sivustosta», read 2026-12-10 13:16:46Z, says nothing of automated access.

```
kuntarekry.py search --host kirkkorekry [--filter <slug>] [--pages N] [--limit N] [--max-age DAYS]
kuntarekry.py ad --url https://kirkkorekry.fi/fi/tyopaikat/<slug>-<key>/
```

**What this walk does that the two sister boards' walk does not:**

- **An open application is not a vacancy.** It is recognised by the first words of its title («Avoin
  haku», «Avoin hakemus», «Avoin työhakemus», «Avoin ilmoittautuminen», «Öppen ansökan»), counted and
  not emitted. The card has no field for it. The 8 of 2026-12-10 close between 2026-12-31 and 2099. A
  post whose title began with those words would be set apart too; none did on that day.
- A posting past its own deadline is counted and not emitted. One that closes today is emitted.
- The record adds `place`, `region`, `employment_type`, `profession` and `closes` (YYYY-MM-DD).
- A page that cannot be read keeps what was read before it, is named, and the run exits 6. A walk that
  ends short of the site's count exits 6 too.

**Checked on 2026-12-10:** 5 postings against their own pages (5560, 5565, 5569, 5464, 5386): title,
employer, town, publication day and deadline agree. The page adds the parish to the employer («Oulun
ev.lut. seurakuntayhtymä, Kiimingin seurakunta»). Over the 46 records, `profession` is empty on one and
nothing else is empty.

**Traps:**

- Each page also holds one empty advertising slot (`is-promoted`, no id). It is not a posting.
- Some postings are in Swedish («diakonitjänst»), their town in Finnish; `language` stays the site's, `fi`.

**Not carried:** the contact block (names, telephones, e-mail), declared by `ad` in `withheld_fields`;
the description, which `ad` leaves out here because the parishes write names and telephones in it. A
telephone or an e-mail in a title is struck out and declared. A person's name in a title would pass.

**Ticket:** #2130 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
