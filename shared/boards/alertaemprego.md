# Board adapter — Alerta Emprego (`www.alertaemprego.pt`, Portugal): shipped as `alertaemprego.py` — the served list to its last card: **1 875 emitted of 1 879 adverts read; the «4247 Emprego» the page states is not their number**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.alertaemprego.pt -->
<!-- script: alertaemprego.py -->
<!-- countries: PT -->
<!-- terms-read: personal-use · https://www.alertaemprego.pt/terms · 2026-12-10 -->
<!-- content: measured · **`alertaemprego.py list`, 2026-12-10 13:50:22–14:17:01Z, exit 0: 157 pages read, 0 unread, 1 879 distinct adverts, 0 repeats, 0 cards misread; 1 875 emitted, 2 of them internships; 4 research grants set aside** · 2026-12-10 -->
<!-- witness: the list's own counters by type of company, which add up to 1879 (2026-12-10); the page's «4247 Emprego» is about twice as many and unexplained · 2026-12-10 -->

**What it is:** a Portuguese general board, named by a national guide to job sites. Temporary-work and
recruitment firms file most of it (1 484 of 1 875 adverts come from Eurofirms Portugal).

**The rules:** `*` allows `/ver-ofertas-empregos` by name, refuses `/backoffice`, `/administrators` and
`/me`, and asks `Crawl-delay: 10`, which the adapter keeps. Only the list is asked, never an advert, a
company or a candidate page.

**The terms** (`https://www.alertaemprego.pt/terms`, read 2026-12-10 13:15:32Z) say nothing on automated
access, nor on giving the content to an AI model. They restrict copying: «Os utilizadores podem usar,
imprimir e fazer download de informações do site somente para esses fins e para nenhuma outra finalidade
pessoal ou comercial. Não é permitido copiar, exibir, transmitir ou distribuir qualquer material do
portal.» «Esses fins» are, in the sentence before it, helping people who look for work. By
`shared/reading-terms.md` this restricts what is kept, not the reading: no text of an advert is kept.

**The route:** `/ver-ofertas-empregos?job_searcher[company]=&p=N`, 12 cards a page, in plain HTML.
157 pages at 10 s or more each: about half an hour, or more if the site is slow.

**The stated total is not the number of adverts.** The page says «4247 Emprego.» and its pager names 354
pages, but every page from the 158th on is empty. The same page counts its adverts by type of company,
and that sum, 1879, is exactly what the walk finds. So the walk ends on the first page that
still writes the count and holds no card. A walk more than 5 % short of the by-company sum exits 6.
The sitemap's 1 879 adverts, measured that morning, agree with the sum.

**The record** comes from the card: title, employer, place, and «Expira em N dias», written as `closes` =
the run's day + N. Five adverts' own pages were compared on 2026-12-10: title, employer, place and
`validThrough` agree.

- **No posting date** on the card, so none in the record. Every card had an expiry.
- **The place in the advert's `JobPosting` is not used**: on 3 of the 5 pages compared it contradicts the
  place the page shows («Viseu» on the page, «Lisboa» in the data).
- **`country`** is PT for a Portuguese district, «Açores», «Madeira» or «Todo o país», and the country the
  card names otherwise. Met beside Portugal: FR (2), NL, IE and ES (1 each). It is None for the 4 adverts that name
  several countries or «Estrangeiro».
- **Internships** are emitted and flagged: the filters «Trainee / Estágio» and «Estágio IEFP» are read first,
  and an explicit title counts too. The filters held 1 and 0.

**Set aside:** research grants («Bolseiro/a de Investigação»), tenders, courses and people looking for
work, on an explicit title. Recruitment events («Open Day …») have no mark of their own and are emitted.

**Never emitted:** the card's teaser. A telephone or an e-mail in a title or an employer's name is
withheld and declared; the run met none. A person's name can still come through as the name of a company
(«company» pages carrying a person's name exist) or inside a title.
