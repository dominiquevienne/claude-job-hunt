# Board measurement — Belmeta (`belmeta.com`, Belarus): an aggregator of Belarusian boards and employers, «95 387 вакансий»; **its rules refuse `/vacansii*`, and the listing the root links is `/вакансии/Беларусь` — the same word in Cyrillic, covered by the rule's intent**; not read

<!-- verified: 2026-12-08 -->

<!-- hosts: belmeta.com -->
<!-- script: none -->
<!-- countries: BY -->
<!-- terms-read: forbids-automation · https://belmeta.com/terms · 2026-12-10 -->
<!-- content: indeterminate · **2026-12-08 15:59:44 UTC: the root 200 (65 101 B), «Работа в Беларуси сегодня, 95000+ вакансий», «Поиск работы в Беларуси среди 95 387 вакансий»; the search form posts to `/vacansii` (refused by `*`: `Disallow: /vacansii*`); the root links `/вакансии/Беларусь`, which the literal rules leave open** — not fetched: the Latin `Disallow` covers the Cyrillic path by its intent (§3 bis, the pilot, 2026-12-08 16:0x UTC) · 2026-12-08 -->
<!-- witness: the root states «95 387 вакансий» (15:59:44 UTC) — an aggregator's figure, not compared · 2026-12-08 -->

**The publisher refuses automated access in writing**, read on 2026-12-10 at 19:10Z: The user undertakes «Не производить поиск, сбор и систематизацию данных других Пользователей, в т.ч. посредством использования компьютерных программ («ботов»).» Bots are named, and the object is the data of other users; the same text lets a vacancy card be shown on another site with a link: «При размещении на Сайтах третьих лиц Карточек вакансий, Карточек Работодателей ссылка на Сайт обязательна.» That permission is the one to cite if an authorisation is ever asked for. Whether the employers' adverts are «data of other users» can be argued; it is read as a refusal until the owner of this project says otherwise. No script is shipped, and no request goes to this host (#2273).

**Named by the Belarus page («Agrégateur biélorusse, reprenant les grands boards et
les sites d'entreprises»), measured 2026-12-08 by the declared client, the guard on
the exact path first, `bin/fetch-body.py`; issue #1784 (under #949).** Not in
`hh.md`'s hosts.

```
rules        /robots.txt            200 — `*`: Disallow /vacansii*, /jobdesc, /redir, /jrd, /viewjob is open,
                                    /gszjclicked (a click-out to gsz.gov.by — it aggregates the State portal)
the root     /                      200, 65 101 B — «95 387 вакансий»; form action /vacansii
the listing  /вакансии/Беларусь     literal verdict: allowed, certain — NOT FETCHED
```

## The rule's intent covers the listing

`Disallow: /vacansii*` refuses the search in Latin letters; the listing the root
links is the same word in Cyrillic (`/вакансии/…`, percent-encoded on the wire),
which no rule names. **We honour the intent of a rule with a hole in it** (paths,
never tokens): the Cyrillic path is the same resource under another spelling,
and the `Disallow` covers it — **settled by that rule, the pilot, 2026-12-08
16:0x UTC; no question to the owner**. Belmeta stays unread.

## Not established

- What the Cyrillic listing serves, and whether it is paged.
- How much of the 95 387 is duplicated from boards already covered (gsz.gov.by,
  joblab.by, rabota.by).
