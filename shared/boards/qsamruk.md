# Board adapter — QSamruk.kz (Kazakhstan), the Samruk-Kazyna group's single recruiting platform: **`qsamruk.py` reads the server-rendered list against the root's «Вакансий N»** — off by default, its terms forbid automated access

<!-- verified: 2026-12-23 -->

<!-- hosts: qsamruk.kz -->
<!-- script: qsamruk.py -->
<!-- countries: KZ -->
<!-- terms-read: forbids-automation · https://qsamruk.kz/page/privacy-policy · 2026-12-23 -->
<!-- terms: forbids-automation · § 5.3.1 · 2026-12-23 -->
<!-- content: measured · **`qsamruk.py list`, 2026-12-23 13:27:41–13:29:06 UTC, exit 0: 777 vacancies read on 40 pages, the root states 762** — the list holds more than the root's counter; published 2026-11 (79) and 2026-12 (698); a salary on 362 · 2026-12-23 -->
<!-- witness: the root's «Вакансий N» — 762 at 13:25:41Z, against 777 distinct on the list · 2026-12-23 -->

**Found by the KZ coverage pass of 23.12** (issue #2792). The platform belongs to the State holding's group: KazMunayGas, KTZ (railways), KEGOC, and 454 «companies and branches» by the root's count. The host is attested by `kmg.kz/en/career` (read 13:25:30Z), which tells external candidates to track vacancies there.

## Refused in writing by the publisher

The platform's user agreement («Пользовательское соглашение», at the address below), § 5.3.1, lists what the user may not do:

> «использовать любые устройства, программы, процедуры, алгоритмы и методы, автоматические устройства или эквивалентные ручные процессы для доступа, приобретения, копирования или отслеживания содержания Портала»

In English: [the user may not] use any devices, programs, procedures, algorithms and methods, automatic devices or equivalent manual processes to access, acquire, copy or monitor the Portal's content.

<https://qsamruk.kz/page/privacy-policy>, read 2026-12-23, before any list. No penalty is stated, no clause names AI, and no directive of `robots.txt` repeats it (`Allow: /`), so `allowed()` cannot see it. `enbek.kz` uses the same wording.

Scope: § 6.1 says the agreement is accepted by registering on the Portal and/or by entering the personal account; whether it binds a reader who never registers is not decided here.

§ 1.2.2 defines the «Пользователь» as a person who has accepted the agreement. **The owner answered the scope question on 2026-12-23 (Q91, #2792): «désactivé par défaut avec possibilité d'activation sur demande de l'utilisateur => affichage d'un disclaimer»** — off by default whatever § 6.1 binds, read only once the user writes the line, with the warning.

**Off by default** (the owner's Q46 and Q48). Until the user writes `boards.qsamruk.terms_acknowledged: true` in their own `config.yml` (`shared/setup.md` 5j), `qsamruk.py` sends nothing to this site, not even for `robots.txt`, and the scan report names the board as not read, with the clause. The run of 2026-12-23 is the single reading allowed to an adapter that is off (Q56).

## Rules

`qsamruk.kz/robots.txt` (13:25:35Z, 22 B): `User-agent: *` / `Allow: /`. No `Crawl-delay`; the run paces itself at 2 s.

## The route

- **The root** states «Соискателей 374 981 · Вакансий 762 · Компаний и филиалов 454» (13:25:41Z).
- **`/vacancy?page=N`** is rendered on the server (Yii, `data-key`), with **20 cards a page**, no total, and a pager window of 10.
- **Each card** carries:
  - the id and link `/vacancy/<id>`;
  - the title and the organisation;
  - the employment type and place;
  - the day published (`dd.mm.yyyy`);
  - a view count, which is not kept;
  - the salary («Зарплата не указана» when none).

## The adapter

```
python3 skills/job-scan/scripts/qsamruk.py list [--pages 60] [--limit N]
```

- **The walk:** read the root's N, then walk the pages until one brings no new vacancy (page 40 on 2026-12-23).
- **The count:**
  - Fewer distinct vacancies than N is partial (exit 6).
  - More is said and is not a failure: the root's counter trailed the list by 15 on the day measured.
  - The `--pages` bound reached is said, exit 0.
- **The record:** id, address (never opened), title, organisation (`employer`), employment type, place, day published, salary when stated.
- **Exits:**
  - 2: an HTTP error, no «Вакансий N» on the root, or no card on page 1 while N > 0.
  - 6: a card without a title, or fewer than N.
  - 7: a refused rule.
  - 8: unreadable rules.
