# Board adapter — IDT/SINE Ceará (`vagas.idt.org.br`, State of Ceará, Brazil, #2486): the state's public list of available vacancies, one JSON answer without an account; `sineidt.py` emits every row, checked against the list's own total, and never the unit staff's names or numbers

<!-- verified: 2026-12-19 -->

<!-- hosts: vagas.idt.org.br, idt.org.br -->
<!-- script: sineidt.py -->
<!-- countries: BR -->
<!-- terms-read: no-clause · https://idt.org.br/politica-privacidade · 2026-12-19 -->
<!-- content: measured · `idt.org.br/vagas-disponiveis/4408` (12:06:24Z) redirects to `vagas.idt.org.br/`, whose own `js/app.js` (12:07:05Z) calls `fetch("/api/vagas")`. `/api/vagas` (12:07:34Z, 858 998 B): **837 vacancies = `total: 837`**, 2 098 posts, 30 municipalities, `ultima_atualizacao: 18/12/2026`. Each row also carries the unit staff's name, a mobile and an e-mail: none is emitted. **Live run of `sineidt.py jobs`, 12:10:52–12:10:54Z: 837 rows emitted, 837 against total 837, 0 unreadable, 0 duplicate, 0 `@` in the output** · 2026-12-19 -->
<!-- witness: the answer's own `total`, 837, equal to its rows; checked on every run · 2026-12-19 -->

**Found by the pilote's survey of the public SINE lists in Brazil's large cities and states**
(2026-12-19, after #1833). The national route (`sine-emprega-brasil.md`) stays closed: no
cipher is weakened and no gov.br wall is crossed. This list needs neither.

**Read on 2026-12-19 by `bin/fetch-body.py` as Claude-User**, with `hote-libre.py` before each
request. `vagas.idt.org.br/robots.txt` answers 404, so there are no rules, for certain.
`idt.org.br/robots.txt` answers a 200 that is its home page, not a rules file.

## Terms of use

*Read 2026-12-19 for #2273.* The list's site links no terms. The service's privacy policy,
`idt.org.br/politica-privacidade` (12:07:17Z), speaks of personal data and the holder's rights.
It holds no clause on use, copying, robots or automatic means, so the result is `no-clause`.

## What a row carries, and what is never emitted

- **Carried:** occupation and CBO code, employer, municipality of work, number of posts, PcD
  status, contract type, education, experience, the salary when the row gives one (636 of 837 do
  not), the date posted, and the SINE unit. The PcD status is said in words: `regular` is null,
  `inclusiva` is «open to all, accessible to people with disabilities» (412), and `exclusiva` is
  «reserved for people with disabilities» (81).
- **The link** is the site's own for one vacancy, `mapa.html?vaga=<id>`.
- **Never emitted:** `responsavel_unidade` (a person's name), `celular_responsavel` (a mobile),
  `telefone_unidade`, `email_contato`, the unit's street address and coordinates. The adapter
  reads only the fields it names. The fields it emits are scrubbed of e-mails and telephone
  numbers all the same.

## What is open

The list is the service's vacancies available now, republished every working day. A row is
emitted while the list's `ultima_atualizacao` is no more than 7 days behind today in Fortaleza
(UTC−3): `open_by: listed`, `list_date`, no `closes`. Beyond that the run emits nothing and is
partial (exit 6). So is a row count that misses `total`, a duplicate id, an unreadable row or an
empty list.
