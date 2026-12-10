# Board measurement — IEFP Online, ofertas de emprego (`iefponline.iefp.pt`, Portugal): the public employment service — **«OFERTA DE EMPREGO (5056)» stated, 10 offers in the HTML, the pager a script**

<!-- verified: 2026-12-10 -->

<!-- hosts: iefponline.iefp.pt -->
<!-- script: none -->
<!-- countries: PT -->
<!-- content: measured · **`/IEFP/pesquisas/search.do?cat=ofertaEmprego` (200, 07:22:14 UTC) states 5056 offers, 5041 in Portugal and 15 abroad, and carries 10 in its HTML; the next pages go through a form the page posts by script** · 2026-12-10 -->
<!-- witness: the page's own 5056 · 2026-12-10 -->

**What it is:** Portugal's public employment service (Instituto do Emprego e Formação Profissional), linked from www.iefp.pt. Its rules path answers 404: no rules.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Beyond the first 10, no address was found.** The pager is a button that posts a form: read it in the code before replaying it, or take the tab.
- **`datePosted` is not a publication date**: the offer read says 2026-12-14, in the future, equal to the planned start. `validThrough` 2026-12-30 is usable.
- The employer is «IEFP I.P.» on every offer read: the real one is not shown, and is said so.
- Internships and training have their own categories. **`cat=cv` is a search of people: never opened.**

**Ticket:** #2139 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
