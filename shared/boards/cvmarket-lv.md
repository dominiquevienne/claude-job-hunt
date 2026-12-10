# Board adapter — CV Market Latvia (`www.cvmarket.lv`): a national board on the same platform as `cvmarket.lt` — `cvmarket.py list --site lv`, **a declared sample of «Darba piedāvājumi», read from the visible cards: 125 distinct ads on 5 pages; no count is stated**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.cvmarket.lv, cvmarket.lv -->
<!-- script: cvmarket.py -->
<!-- countries: LV -->
<!-- content: measured · **`cvmarket.py list --site lv` (the default sample, 5 pages) read `/darba-piedavajumi` and `?start=25…100` on 2026-12-08 23:18:50–23:18:59 UTC: 125 rows, 125 distinct ads** — title, employer and place on all 125, pay on 124, a date on 123 (109 on 2026-12-08, 14 on 2026-12-07), 2 in a form not read; Rīga 92, Ropažu novads 7, Mārupe 5 · 2026-12-08 -->
<!-- witness: none stated — the page shows no count; the pager's last page starts at `?start=1500`, a bound read from the pager and printed as such, never the denominator of the sample · 2026-12-08 -->
<!-- terms: forbids-automation · article 2.10 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, article 2.10, and sets a penalty for it:

> «Lietotājam nav atļauts izmantot Tīmekļa vietni ar tādu programmatūru vai ierīču palīdzību, kurās tiek izmantoti automātiskie robotu vaicājumi. Ja Lietotājs neievēro šo noteikumu, CV Market ir tiesīgs piedzīt no jebkura šī noteikumu pārkāpēja 10 000 eiro par katru pārkāpumu. Ikviens vaicājums, ar kuru tiek pārkāpts šis noteikums, ir uzskatāms par atsevišķu (individuālu) pārkāpumu.»

In English: the user may not use the site with software or devices that make automatic queries without a person; for a breach the company may claim 10 000 euros from each offender for each violation, and every query that breaks this rule counts as a separate violation.

<https://www.cvmarket.lv/agreements.php>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the same article 2.10, with the same penalty, stands on the three sites of this company, each in its own language: https://www.cvmarket.lt/agreements.php, https://www.cvmarket.lv/agreements.php and https://www.cvkeskus.ee/agreements.php.

The Lithuanian text, which the grouped warning quotes for the three sites:

> «Naudotojas įsipareigoja nenaudoti Internetinės svetainės per programinę įrangą ar prietaisus, leidžiančius atlikti automatinius tyrimus be žmonių dalyvavimo. Pažeidus šią sąlygą, CV Keskus OU filialas turi teisę reikalauti iš kiekvieno pažeidėjo sumokėti 10 000 eurų baudą už kiekvieną pažeidimą. Kiekvienas šios nuostatos sąlygas pažeidžiantis tyrimas laikomas atskiru (individualiu) pažeidimu.»

**Off, and held.** The penalty is 10 000 euros for each violation, and each query is one. `cvmarket.py` sends nothing to this site, not
even for `robots.txt`, and no tab is opened on it. The line `boards.cvmarket-lv.terms_acknowledged: true` does not change that for now:
the publisher sets a penalty for each violation, and what to do about it is a question put to the owner (Q51). The scan report names the board as not read, with the clause. What follows was measured before
the sentence was found (#2273).

**Second national board for Latvia's second-adapter level; the public service is read by
`cvvp.py` (#1792). Named on the Latvia page; measured 2026-12-08 23:16:53–23:18:59 UTC;
issue #1851.** The Lithuanian site is `cvmarket-lt.md` (#1850): one platform, one script,
`--site lt|lv`.

```
rules        /robots.txt            `*` opens /darba-piedavajumi and ?start=N (certain)
the list     /darba-piedavajumi     200: 25 ads, the same <article data-component-jobId> card as cvmarket.lt
the pager    ?start=25 … 1500       written by the page; no count stated
```

**What differs from Lithuania**: the host and path; the ids, a separate sequence (1664580
here, 2312552 in LT on the same evening) — so the ledger is `cvmarket-lv:<id>`; and the
relative date in Latvian («pirms 10 stundām», «pirms 3 dienām», «vakardien» = yesterday,
16 of 125 on the first run). A form not recognised is emitted without a date. **The 2
undated ads of the measured run (1662453, 1662454, page 2, re-read 2026-12-08 23:23:39 UTC)
show «atlikušas 3 dienas» — «3 days remaining»: the time left before the ad EXPIRES, not
when it was posted**; it is not turned into a posting date. **It is emitted as
`valid_through`** = Riga's date + N (a deadline the board writes; re-run 2026-12-08
23:30:38–23:30:47 UTC: 2 rows, `valid_through: 2026-12-12`, 0 rows with neither date).

**The same trap as in Lithuania**: the card's analytics `data-event` named another ad in 20
of 25 cards of the first page; it is never read, and every title was checked against its
own link's slug (25 of 25). See `cvmarket-lt.md`.

Descriptions, logos, ad pages and CVs never leave; title and employer are scrubbed of
contacts — none was found on the run.
