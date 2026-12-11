# Board adapter — Posturi.gov.ro (`posturi.gov.ro`, Romania): shipped as `posturi_gov_ro.py` — **the government's portal of public vacancies; more than half of the adverts it shows as live no longer take applications, and the adapter sets them aside**

<!-- verified: 2026-12-10 -->

<!-- hosts: posturi.gov.ro -->
<!-- script: posturi_gov_ro.py -->
<!-- countries: RO -->
<!-- terms-read: none-found · https://posturi.gov.ro/ · 2026-12-10 -->
<!-- content: measured · **`posturi_gov_ro.py list --county cluj` (posted in the last 30 days), 2026-12-10 20:02:51–20:07:49Z, exit 0: 131 stated, 128 met, 127 opened, 53 emitted; 74 past their last day to apply, 1 cancelled, 0 unread.** The whole site stated 3 162 at 19:49Z · 2026-12-10 -->
<!-- witness: the total the site writes above its list, for the same filters; 3 of the 131 were not met, because the order moves (the list was then read twice at most, three times since) · 2026-12-10 -->

**What it is:** the portal where Romania's public bodies (hospitals, schools, town halls, ministries) must post
their contests for contract staff. Run by the Government of Romania. Adverts are in Romanian.

**The rules:** `robots.txt` has one group, `*`, which refuses `/wp-admin/` only. We present ourselves as
Claude-User, 2 s between requests.

**The terms:** the footer says that going on «implică acceptarea termenilor şi condiţiilor», but no page of terms
is linked, and the site's own sitemap of pages names none. The pages «Despre» and «Ghid» were read too: no
clause on robots, copying or reuse. If a page of terms appears, read it first.

**The date the site shows is not the deadline.** «Termen», repeated as `validThrough`, is the end of the contest.
The first advert read says «Termen 2027-01-21» and takes files until 24.12.2026; it stays «Publicat» until the end.
So the last day to apply is read in the text, and three fields keep the three things apart:

| Field | What it is |
|---|---|
| `apply_by` | the one date the text gives for handing in the file |
| `apply_by_max` | when the text can be read in several ways, the latest of them; when it has no such line, the day the files are sorted or the written test is sat |
| `contest_ends` | the site's «Termen» |

On the run above, 37 of the 53 rows have `apply_by`, 10 have only `apply_by_max`, 6 have neither. **Check the last
two kinds on the page before anything else.**

**How far that reading was checked.** On 141 distinct adverts of the day, the sentence behind each advert set aside
was read by hand. That found one error, since corrected: a long postal address stood between the words and the dates,
and an advert open until 21.12 was hidden. The time between posting and last day clusters at 13 to 15 days, which is
the «10 zile lucrătoare» (ten working days) the adverts quote. A date less than 3 days after the posting is not
believed. Wordings not met that day may still be misread.

**The route:** `/toate-posturile/`, 12 adverts a page, newest first, with the site's own filters: `--county`,
`--search`, `--days` (30 by default, 0 for no limit). **An unknown county answers «0 anunțuri» with no error**, so
the script refuses one it does not know. The order moves while the list is read: the whole list is read before any
advert is opened, again up to twice if some are missing, and what is still missing is counted.

**The size of a run:** each advert is opened, at most 150 by default (`--max-adverts`). The whole country posts about
75 a day: **give a county or a word.** A run that reaches the ceiling says how many adverts it did not open.

**Never emitted:** the text (it names contact persons, telephones and e-mails), the attached file, the employers' area.
The archive is another host, not read. One advert can cover several posts; the number is in the title or the text.
