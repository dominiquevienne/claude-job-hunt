# Board adapter — employment.kg (Kyrgyzstan): a national board — `employment_kg.py list`, **the list read from the call the site's own script writes, against the total it states: 59 = 59 on 3 pages**

<!-- verified: 2026-12-09 -->

<!-- hosts: employment.kg -->
<!-- script: employment_kg.py -->
<!-- countries: KG -->
<!-- content: measured · **`employment_kg.py list` read `/ajax/vacancies?query=&city_id=&scope_id=&busyness_id=&page=1…3` on 2026-12-09 04:00:12–04:00:17 UTC: 59 rows, 59 distinct ads, equal to the hidden «59 вакансий»** — title, salary, city, employment type and age label on 59 of 59, employer on 58 (the board's card for 33654 carries none); 57 «Опубликована», 2 «Обновлена»; dated to the day: 23 `posted`, 1 `updated`; 35 kept as weeks/months labels; Бишкек 40, Каракол 8, Ош 6; contacts withheld on 0 · 2026-12-09 -->
<!-- witness: «Всего 59 вакансий» on `/vacancies` and `<div class="total">59 вакансий` in the call's answer, read equal; `show_load_more` 1, 1, 0 on pages 1–3 · 2026-12-09 -->

**Kyrgyzstan's third adapter, after `lalafo_kg.py` and `diesel_elcat.py`. Measured
2026-12-09 03:55:37–04:00:17 UTC; issue #1861.** The address comes from a search result
naming an ad page of the board (`employment.kg/vacancies/30740`); nothing was composed.

```
rules        /robots.txt   «User-agent: * / Disallow:» — everything open (certain);
                           no Crawl-delay — the pace is ours, 2 s; no Sitemap
the list     /vacancies    «Всего 59 вакансий», an empty `filtered_container`, «Показать еще»
the call     /ajax/vacancies?query=&city_id=&scope_id=&busyness_id=&page=N
                           — written by the site's js/common.js: 20 `<li>` cards a page,
                           hidden `total` and `show_load_more` (0 on the last page)
the ad page  /vacancies/<id>   the contact's TELEPHONE — never opened
```

**Why the call, and on what condition.** The list page's HTML carries no ad; the site's own
script asks `$.get('/ajax/vacancies', form.serialize() + "&page=" + page)` with the form's four
fields empty. **The pilot's decision (d), 2026-12-09 (#1861)**: the address is written by the
site's script itself — not a library's internals, as North Macedonia's DevExpress callback was
(#1855, a tab there) — so it is read over HTTP. **On one condition**: jQuery adds
`X-Requested-With` on its own; **the call answered without it** (200, 20 cards, 03:59:25 UTC),
so it is not sent, and if the call ever stops answering without it the header is NOT added —
the run exits 2 and says the fallback is a tab.

**The age.** Each card says «Опубликована» (published) or «Обновлена» (updated) «N … назад»:
the words are kept verbatim in `age_label`; minutes and hours give today's date and «N
дней» N days back (Asia/Bishkek), under `posted` or `updated` as the card says; «неделю»,
«N недели» and «месяц» are too coarse for a date and stay a label.

**Fields.** `id` and `ledger_id` (`employment_kg:<id>`), `url`, `title`, `employer`, `salary`
as shown («от 43000 сом до 87450 сом», «зарплата не указана»), `city`, `employment`,
`age_label`, `posted` or `updated`. Title and employer are scrubbed of telephones and e-mails.

**Exit codes.** 2: the first call in error (never retried with the header), or no card and
no stated zero (an empty answer is read twice, ten seconds apart). 6: a later page in error;
the rows read are printed. 7/8: the rules refuse or cannot be read.
