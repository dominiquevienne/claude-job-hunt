# Board adapter — Wenak, وظائف فلسطين (`www.wenak.ps`, Palestine): the jobs section of a Palestinian classifieds site — shipped as `wenak.py`, the server-rendered list read page after page to the last page its pager names; no advert page, no description

<!-- verified: 2026-12-08 -->

<!-- hosts: www.wenak.ps, wenak.ps -->
<!-- script: wenak.py -->
<!-- countries: PS -->
<!-- terms-read: no-clause · https://www.wenak.ps/p/seller-terms-conditions · 2026-12-10 -->
<!-- content: measured · **`wenak.py list` read `/jobs` and `/jobs?page=2` on 2026-12-08 14:44:31–14:44:33 UTC: 56 distinct adverts on the 2 pages its pager named (31 + 25, no repeat)** — title, employer, field, place, posting date and deadline filled on all 56; 24 in Ramallah and al-Bireh, 9 Nablus, 8 Hebron, 5 Jerusalem; dated 2026-10-08 to 2026-12-08 · 2026-12-08 -->
<!-- witness: none — the page states no count; the run prints the pages its pager named, the pages read and the repeats met · 2026-12-08 -->

**Found by the search of the countries at zero (the order of 27.09; the pilot's
list of 2026-12-08: Palestine had one card, Tanqeeb), measured 2026-12-08
14:40–14:43 UTC by the declared client, the guard on the exact path first,
`bin/fetch-body.py`; issue #1769.** No other issue named the host or the board.

```
rules          /robots.txt     200 — `User-agent: *`, `Disallow:` empty: open, certain
the list       /jobs           200, 989 415 B — «وظائف فلسطين», 31 rows, pager names page 2
               /jobs?page=2    200, 872 242 B — 25 rows, pager names pages 1 and 2
the adapter    wenak.py list   56 distinct, 14:44:31–14:44:33 UTC
```

## What a row gives, and where each field is read

- **The row** is `div.job-row-v9#job-<id>`; it is read only up to the next row.
- **The employer** is the row's link text (`a.company-name`), the link being
  `/job/<id>.html` — the address emitted.
- **The field, the place and the posting date** are the three icon-labelled items
  (briefcase, map marker, calendar). The place is a governorate, «عن بعد» for
  remote, «مناطق الداخل» for inside the Green Line.
- **The title is printed only in the row's own share links** — the mail subject
  «وينك من زمان - <title>». It is read there and nowhere else; a row without that
  link is emitted with `title: null` and the run says how many — never guessed
  from the description.
- **The deadline** is read under its label, «اخر موعد للتقديم» or «Deadline».

## What is never emitted

**The description.** It is in the list markup, and posters write phone numbers
and e-mail addresses into it. The record carries none of it; the test asserts
that a number and an address planted in a fixture's description never reach the
output, and the real run of 2026-12-08 carried no `@` and no phone-shaped number.
**No advert page is opened.**

## Not established

- Whether closed adverts stay listed: the deadline is emitted as printed, and no
  row is dropped on it.
- The size of the whole site: «وينك من زمان» also carries real-estate and other
  classifieds; only `/jobs` is read.
