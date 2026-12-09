# Board measurement — employment.kg (Kyrgyzstan): a national board — **«Всего 59 вакансий» stated, and the list's HTML carries no ad: a script call fills it**; no adapter yet, the route awaits the pilot's decision (#1861)

<!-- verified: 2026-12-09 -->

<!-- hosts: employment.kg -->
<!-- script: none -->
<!-- countries: KG -->
<!-- content: indeterminate · **`/vacancies` (200, 15 862 B) states «Всего 59 вакансий» and carries 0 ad links: its `filtered_container` is filled by `js/common.js` through `$.get('/ajax/vacancies', form + "&page=N")`, never composed; the home page links the 3 newest ads, the HTML site map none; 2026-12-09 03:55:37–03:57 UTC** — 59 is the page's statement, not a read · 2026-12-09 -->
<!-- witness: «Всего 59 вакансий» on `/vacancies`, 2026-12-09 03:55:51 UTC — stated, not yet read against · 2026-12-09 -->

**Measured 2026-12-09 for Kyrgyzstan's second-adapter level; issue #1861.** The address
comes from a search result naming an ad page of the board (`employment.kg/vacancies/30740`);
nothing was composed.

```
rules        /robots.txt   «User-agent: * / Disallow:» — everything open (certain);
                           no Crawl-delay, no Sitemap
the list     /vacancies    «Всего 59 вакансий», an empty `filtered_container`, and
                           «Показать еще» (data-page="1") — the cards come from a script
the ad page  /vacancies/<id>   title, employer, city, salary, employment type,
                           «Опубликована N дней назад», «Истёк срок подачи заявок» when
                           closed — and the contact's TELEPHONE, never emitted
```

**Why no adapter yet.** The only list is the one the site's own script fetches; reading it
over HTTP means composing that call. North Macedonia's public service raised the same class
(#1855, the pilot's decision (c): a browser tab that clicks the page's own button, never a
composed call). The decision is the pilot's, written on #1861.
