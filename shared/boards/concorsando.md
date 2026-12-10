# Board adapter — Concorsando (`www.concorsando.it`, Italy): shipped as `concorsando.py` — **a selection of public competitions by the site's own words: 54 cards on one page, 54 emitted, 29 of them linking inPA; never summed with `inpa`**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.concorsando.it -->
<!-- script: concorsando.py -->
<!-- countries: IT -->
<!-- terms-read: no-clause · https://www.concorsando.it/blog/policy/ · 2026-12-10 -->
<!-- content: measured · **`concorsando.py list`, 2026-12-10 13:33:17–13:35:07Z, exit 0: 54 cards, 0 repeats, 54 emitted, 0 closed, 1 not open for applications yet; official pages on www.inpa.gov.it 29, www.gazzettaufficiale.it 9, 16 on other hosts; 29 rows carry `same_as`.** Earlier measurement: 56 on the same page at 08:12:02Z · 2026-12-10 -->
<!-- witness: none — the site states no total, and the page says it selects · 2026-12-10 -->

**What it is:** an Italian site that prepares candidates for public competitions («concorsi») and lists
on one page the ones it finds worth announcing.

**A selection and a secondary source.** The page says: «I bandi sono selezionati per rilevanza e numero
di posti disponibili e provengono da Gazzetta Ufficiale, portale InPA, Bollettini Regionali e siti
istituzionali». On 2026-12-10 no notice had fewer than 10 posts. **Its count is never the country's, and
it is never summed with the adapter `inpa`.** `aggregated_from` is the host of the official page the
notice links. `same_as: "inpa:<id>"` is written only when that link is one inPA notice, in the form
`inpa.py` writes. The 25 other rows may be on inPA too; this does not say. It also overlaps
TiConsiglio (`ticonsiglio.md`).

**The rules:** `*` forbids `/batterie/*` only, and writes no `Crawl-delay` (read 2026-12-10 13:14Z). Our
pace is 2 s.

**The terms** it links, `https://www.concorsando.it/blog/policy/` (read 2026-12-10 13:28:09 UTC, per
`shared/reading-terms.md`), are the «Termini e condizioni di utilizzo del simulatore quiz di
Concorsando.it». They govern its quiz simulator: nothing on automated access, nothing on giving content
to an AI model, nothing on the competition pages.

**The route:** `/blog/concorsi-pubblici-non-scaduti/` carries every card in its HTML, with no pager.
Each notice's own page is then opened, for the employer, the opening day and the official link. Its
script also has data addresses (`wp-json/filtribandi/v1/…`): not used.

**The record:** one row per notice, `posts` being the number its title begins with. `opens` matters: a
notice can be listed months before applications open (the trainees of the Corte dei Conti, 2027-03-12).
In the run above no field was empty but `same_as`.

**Not carried:** the description, and the employer's street address, which is an office and not the
place of work.

**What can still slip through:** a traineeship listed among the competitions («100 posti di tirocinanti
presso la Corte dei Conti») is emitted as the site lists it. `education` is the site's broad label
(«Laurea»), not the qualification required.

**Never:** an account, a CV or a job-seeker section, a contact.
