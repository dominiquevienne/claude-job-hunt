# Board adapter — Palestinian Employment Fund, البوابة الفلسطينية للتشغيل (`e.pef.ps`, Palestine): shipped as `pef.py` — **the job list and every page its pager writes; two entries on 2026-12-13, both published by the fund, one stating 0 vacancies and one an unspecified number**

<!-- verified: 2026-12-13 -->

<!-- hosts: e.pef.ps -->
<!-- script: pef.py -->
<!-- countries: PS -->
<!-- terms-read: none-found · https://e.pef.ps/ · 2026-12-10 -->
<!-- content: measured · **`checked_run.py run pef.py list`, 2026-12-13 18:26:40–18:26:41Z, exit 0, contract held: 1 list page of 1, 2 entries read, 2 emitted (open), 0 closed; vacancies: one «غير محدد», one 0** · 2026-12-13 -->
<!-- content: measured · **`/ar/Jobs` and `/ar/Jobs?type=Jobs` 200 (37 015 / 37 043 B) at 14:42 UTC: «قائمة فرص التشغيل», ONE entry — «خريجين وفنيين وعمال - قطاع غزة», الصندوق الفلسطيني للتشغيل, posted 2024-12-02, closing 2026-12-31, «عدد الشواغر: 0»; the pager names page 1 only** · 2026-12-08 -->
<!-- witness: the entry's own «عدد الشواغر: 0» (vacancies: 0) · 2026-12-08 -->

**No terms of use found**, 2026-12-10 at 18:24Z: The footer links «عن المنصة» only, a text on the fund’s mission.

## Shipped 2026-12-13 as `pef.py` (#1774)

Measured again on 2026-12-13 at 18:25:07Z: `/ar/Jobs` 200, 39 777 B, **two entries**, both published by the fund, on
the one page the pager writes («الأخيرة» → `PageNumber=1`).

```
#10048  «اعلان موجه للباحثين عن عمل في الضفة الغربية والقدس»   posted 2026-10-18, closes 2026-12-17, vacancies «غير محدد»
#7231   «خريجين وفنيين وعمال - قطاع غزة» (Gaza)               posted 2024-12-02, closes 2026-12-31, vacancies 0
```

**#10048 is a call addressed to job seekers in the West Bank and Jerusalem, and states no number of posts.** That is
an observation on the entry, not a sort: both entries are emitted as the board publishes them.

- **What a run reads:** `/ar/Jobs`, then every page up to the last one the pager writes (`?PageNumber=N`). It
  emits each entry whose closing date has not passed, with `posted`, `closes`, `vacancies` (the stated integer, or
  null for «غير محدد»), `location` when given, `working_time` and `sector`. A closed entry is counted, not emitted.
- **The page's own script** carries a `job-block` template for its sorting. It is removed before the entries are
  read: on the first live run it was read as an entry that did not read.
- **Live:** `checked_run.py run pef.py list`, 18:26:40–18:26:41Z, exit 0, contract held: 1 page, 2 entries, 2
  emitted.

## Measured 2026-12-08 — one entry stating 0 vacancies

**Found by the search of the countries at zero (the pilot's list of 2026-12-08),
measured 2026-12-08 14:40–14:42 UTC by the declared client, the guard on the exact
path first, `bin/fetch-body.py`.** The Fund (presidential decree no. 9 of 2003)
runs projects, trainings and placements; its portal's job list is what is
measured here.

```
rules        /robots.txt          serves the portal's HTML — no rules, `certain: False` (#283: open)
the portal   /                    200, 33 251 B — «PEF»; menu: Featured, Jobs, NewOpp, trainings (paid, unpaid)
the list     /ar/Jobs             200, 37 015 B — one entry, the pager names page 1 only
             /ar/Jobs?type=Jobs   200, 37 043 B — the same entry
```

- **A zero is the board's state, not a failure.** The one entry is a standing
  call for Gaza Strip graduates, technicians and workers that states 0
  vacancies.
- **Not read**: the training lists (`type=NonPaidTraining`, paid on-the-job
  training) and the Fund's projects — they are not job adverts.
- **What would make it an adapter** (2026-12-08): a list holding vacancies. On
  2026-12-13 the list held a second entry, and the adapter was built (above).
