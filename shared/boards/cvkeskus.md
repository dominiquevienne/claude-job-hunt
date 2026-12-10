# Board adapter — CV Keskus (`www.cvkeskus.ee`, Estonia): a national board, the third site of the CV Market platform — `cvmarket.py list --site ee`, **a declared sample of «Tööpakkumised», read from the visible cards: 125 distinct ads on 5 pages; no count is stated**

<!-- verified: 2026-12-08 -->

<!-- hosts: www.cvkeskus.ee, cvkeskus.ee -->
<!-- script: cvmarket.py -->
<!-- countries: EE -->
<!-- content: measured · **`cvmarket.py list --site ee` (the default sample, 5 pages) read `/toopakkumised` and `?start=25…100` on 2026-12-08 23:27:16–23:27:25 UTC: 125 rows, 125 distinct ads** — title, employer and place on all 125, pay on 83, a date on 124 (103 on 2026-12-08, 21 on 2026-12-07); Tallinn 64, Harjumaa 13, Tartu 11 · 2026-12-08 -->
<!-- witness: none stated — the page shows no count; the pager's last page starts at `?start=3150`, a bound read from the pager and printed as such, never the denominator of the sample · 2026-12-08 -->
<!-- terms: forbids-automation · article 2.10 · 2026-12-10 -->

## Refused in writing by the publisher

The publisher refuses automated access in its terms of use, article 2.10, and sets a penalty for it:

> «Kasutajal on keelatud kasutada Veebikeskkonda tarkvara või vahendite abil, mis võimaldavad teha ilma inimese sekkumiseta automaatseid päringuid. Käesoleva punkti rikkumisel on CV Keskusel õigus nõuda igalt rikkujalt leppetrahvi 10 000 eurot iga rikkumise eest. Sealjuures loetakse eraldi rikkumiseks iga päringut, mis rikub käesolevas punktis kokkulepitut.»

In English: the user may not use the site with software or devices that make automatic queries without a person; for a breach the company may claim 10 000 euros from each offender for each violation, and every query that breaks this rule counts as a separate violation.

<https://www.cvkeskus.ee/agreements.php>, read 2026-12-10. No directive of `robots.txt` repeats it, so
`allowed()` cannot see it.

Scope: the same article 2.10, with the same penalty, stands on the three sites of this company, each in its own language: https://www.cvmarket.lt/agreements.php, https://www.cvmarket.lv/agreements.php and https://www.cvkeskus.ee/agreements.php.

The Lithuanian text, which the grouped warning quotes for the three sites:

> «Naudotojas įsipareigoja nenaudoti Internetinės svetainės per programinę įrangą ar prietaisus, leidžiančius atlikti automatinius tyrimus be žmonių dalyvavimo. Pažeidus šią sąlygą, CV Keskus OU filialas turi teisę reikalauti iš kiekvieno pažeidėjo sumokėti 10 000 eurų baudą už kiekvieną pažeidimą. Kiekvienas šios nuostatos sąlygas pažeidžiantis tyrimas laikomas atskiru (individualiu) pažeidimu.»

**Off, and held.** The penalty is 10 000 euros for each violation, and each query is one. `cvmarket.py` sends nothing to this site, not
even for `robots.txt`, and no tab is opened on it. The line `boards.cvkeskus.terms_acknowledged: true` does not change that for now:
the publisher sets a penalty for each violation, and what to do about it is a question put to the owner (Q51). The scan report names the board as not read, with the clause. What follows was measured before
the sentence was found (#2273).

**Third national source for Estonia's second-adapter level, after the public service
(`tootukassa.py`, #1791, not re-measured) and CV.ee (`cvonline.py`). Measured 2026-12-08
23:25:50–23:27:32 UTC; issue #1852.** Same platform as `cvmarket-lt.md` (#1850) and
`cvmarket-lv.md` (#1851): one script, `--site lt|lv|ee`.

```
rules        /robots.txt          857 B — `*` withholds the CV pages, registration, login, /send-cv/,
                                  /job-questions/; /toopakkumised and ?start=N open (certain)
the feed     /rss-listings.xml    named by the rules: 142 items, link + pubDate + title only — not the route
the list     /toopakkumised       200: 25 ads, the same <article data-component-jobId> card
the pager    ?start=25 … 3150     written by the page; no count stated
```

**What differs**: host, path, ledger `cvkeskus:<id>`, and the relative date in Estonian —
«N tundi tagasi» (hours), «N päeva tagasi» (days), and «päev tagasi» with no number («a day
ago», 21 of 125 on the first run, read as one day). **The 1 undated ad of the measured run
(1068375, page 5, re-read 23:27:32 UTC) shows «2 päeva jäänud» — «2 days left»: the time
before the ad EXPIRES, not its posting date**; it is not turned into a posting date but
**emitted as `valid_through`** = Tallinn's date + N (re-run 2026-12-08 23:30:47–23:30:56
UTC: 1 row, `valid_through: 2026-12-11`, 0 rows with neither date).

**The same trap**: the card's analytics `data-event` named another ad in 21 of 25 cards of
the first page; never read; every title checked against its own slug (25 of 25).

Descriptions, logos, ad pages and CVs never leave; title and employer are scrubbed of
contacts.
