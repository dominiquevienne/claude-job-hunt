# Board adapter — CV Market (`www.cvmarket.lt`, Lithuania): a national board — shipped as `cvmarket.py`, **a declared sample of «Visi darbo skelbimai», read from the visible cards: 125 distinct ads on 5 pages; no count is stated**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.cvmarket.lt, cvmarket.lt -->
<!-- script: cvmarket.py -->
<!-- countries: LT -->
<!-- terms-read: forbids-automation · https://www.cvmarket.lt/agreements.php · 2026-12-10 -->
<!-- content: measured · **`cvmarket.py list` (the default sample, 5 pages) read `/darbo-skelbimai` and `?start=25…100` on 2026-12-08 23:11:10–23:11:19 UTC: 125 rows, 125 distinct ads** — title, employer and place on all 125, pay on 123, a date on 124 (110 on 2026-12-08, 14 on 2026-12-07); Vilnius 44, Kaunas 27, Šiauliai 9 · 2026-12-08 -->
<!-- witness: none stated — the page shows no count; the pager's last page starts at `?start=3400`, a bound read from the pager and printed as such, never the denominator of the sample · 2026-12-08 -->
<!-- terms: forbids-automation · article 2.10 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, article 2.10, and sets a penalty for it:

> «Naudotojas įsipareigoja nenaudoti Internetinės svetainės per programinę įrangą ar prietaisus, leidžiančius atlikti automatinius tyrimus be žmonių dalyvavimo. Pažeidus šią sąlygą, CV Keskus OU filialas turi teisę reikalauti iš kiekvieno pažeidėjo sumokėti 10 000 eurų baudą už kiekvieną pažeidimą. Kiekvienas šios nuostatos sąlygas pažeidžiantis tyrimas laikomas atskiru (individualiu) pažeidimu.»

In English: the user may not use the site with software or devices that make automatic queries without a person; for a breach the company may claim 10 000 euros from each offender for each violation, and every query that breaks this rule counts as a separate violation.

<https://www.cvmarket.lt/agreements.php>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

The same article, with the same penalty, stands on the three sites of this company, each in its own language.

Penalty: 10 000 euros from each offender for each violation, and each automatic query is one.

**Off by default.** Until the user writes `boards.cvmarket-lt.terms_acknowledged: true` in their own `config.yml`
(`shared/setup.md` 5j), `cvmarket.py` sends nothing to this site, not even for `robots.txt`, no tab is opened on it, and the
scan report names the board as not read, with the clause. The warning says the sum, and that the user is the one who would owe
it (#2350). What follows was measured before the sentence was found (#2273).

**Second in the order for Lithuania, after the public service, which gives our client
Cloudflare's challenge (`uzt-lt.md`, #1849). Named on the Lithuania page; measured
2026-12-08 23:08:35–23:11:19 UTC; issue #1850.** The data's address was read in the home
page; no tab was opened.

```
rules        /robots.txt          `*` opens /darbo-skelbimai and ?start=N (certain)
the list     /darbo-skelbimai     200: 25 ads, each an <article data-component-jobId>: title (h2),
                                  employer (span.job-company), place (span.location), pay
                                  (div.salary-block), a relative date («prieš 8 val.»)
the pager    ?start=25 … 3400     written by the page; no count stated anywhere
```

## The trap: the analytics on the card name another ad

Each `<article>` also carries a `data-event` JSON (the page's analytics, with `item_id`,
`item_name`, `item_category`, `affiliation`…). **On 2026-12-08 its `item_id` and
`item_name` belonged to ANOTHER ad in 19 of the 25 cards of the first page** — the id did
not match the card's `jobId`, and the title was not in the card. The adapter reads the
visible card only; category and job type, which only the analytics carry, are not emitted.
Every emitted title was checked against its own link's slug on the measured page (25 of 25).

## What it reads, and what it says it did not

N pages (5 by default, `--pages N`), two seconds apart, the site's order. The run prints
the rows read, the repeats, the short pages and the pager's last `start` — a bound, not a
count. A relative date in minutes, hours or days becomes a date from the run's UTC clock;
any other form is kept as `posted_label`. The pay is emitted as written (the site writes
«€/val.» on some cards, as served).

## What never leaves

Descriptions, logos, ad pages, CVs. Title and employer are scrubbed of e-mail addresses
and telephone numbers; none was found on the run.
