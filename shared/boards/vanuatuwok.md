# Board adapter — Vanuatu Wok (`vanuatuwok.vu`, Vanuatu): a JobRoller board — `vanuatuwok.py list`, **2 pages through the list's own link, 28 distinct entries of which 3 are calls for quotations or expressions of interest, marked `tender` — 12 not carried by Wok i Kik**

<!-- verified: 2026-12-09 -->

<!-- hosts: vanuatuwok.vu -->
<!-- script: vanuatuwok.py -->
<!-- countries: VU -->
<!-- terms-read: none-found · https://vanuatuwok.vu/ · 2026-12-10 -->
<!-- content: measured · **`vanuatuwok.py list` on 2026-12-09 04:39:21 UTC: `/jobs` then `/jobs/page/2/`, no page 3 linked — 28 distinct entries (4 featured), 3 of them calls for quotations or expressions of interest marked `tender`** — title, company, location, type and posting date on 28 of 28, closing date on 27 (one card has no «days left»); posted 2026-07-14 → 2026-12-04, closing up to 2027-01-14; contacts withheld on 0 · 2026-12-09 -->
<!-- content: measured · **against Wok i Kik's run of 04:24:47 UTC (`wokikik.md`): 16 of the 28 are there as «Open VW», 12 are not** · 2026-12-09 -->
<!-- witness: the walk to the page with no next link; the board states no total · 2026-12-09 -->

**Vanuatu's fifth adapter, after `pacificislandjobs`, `psc_vu.py`, `wokikik.py` and
`dailypostjobs.py`. Measured 2026-12-09 04:30:38–04:39:21 UTC; issue #1867.** The address comes
from Wok i Kik's own cards («Open VW»); nothing was composed.

```
rules        /robots.txt   `*`: Disallow /wp/wp-admin/ (Allow admin-ajax.php); a second `*`
                           group, empty Disallow; Sitemap: /sitemap_index.xml; no Crawl-delay
the list     /jobs         «Featured Jobs» (4) then «Latest Jobs» (20), `<li class="job …">`
             /jobs/page/2/ «Latest Jobs (page 2)», 8; linked from page 1, no page 3
the ad page  /jobs/<slug>/ not opened
```

**Why an adapter when Wok i Kik links this board** (the pilot's rule, 2026-12-09): 12 of its 28
entries are not in Wok i Kik, and every entry carries its type and posting date.

**Fields.** `id` (the slug), `ledger_id` (`vanuatuwok:<slug>`), `url`, `title`, `employer`
(the company line after the title), `place`, `type`, `posted` (from «4 Dec» + the year span),
`closes` (today in Pacific/Efate plus the hidden «N days left», so ± one day around midnight),
`featured`, and `tender: true` for a call for quotations, proposals, tenders or expressions of
interest — a procurement notice the board mixes with its jobs. A featured ad also listed under
«Latest Jobs» is read once. Title and company are scrubbed of telephones (7-digit plan, #1829)
and e-mails; logos never leave.

**Exit codes.** 2: the first page in error or empty (read twice, ten seconds apart). 6: a later
page failed, or a card could not be read; the entries read are printed. 7/8: the rules refuse or
cannot be read.
