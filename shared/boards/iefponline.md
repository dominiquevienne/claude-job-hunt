# Board measurement — IEFP Online, ofertas de emprego (`iefponline.iefp.pt`, Portugal): the public employment service — **«OFERTA DE EMPREGO (5056)» stated, 10 offers in the HTML, the pager a script**

<!-- verified: 2026-12-11 -->

<!-- hosts: iefponline.iefp.pt -->
<!-- script: none -->
<!-- countries: PT -->
<!-- terms-read: none-found · https://www.iefp.pt/politica-de-privacidade-de-dados-pessoais · 2026-12-10 -->
<!-- content: measured · **a real tab, 2026-12-10 08:12:04 UTC: the page's own button «Próximos» turns the page; pages 1 and 2 hold 10 offers each, none in common. 5056 is the total the page stated over HTTP at 07:22:14 UTC** · 2026-12-10 -->
<!-- content: measured · **`/IEFP/pesquisas/search.do?cat=ofertaEmprego` (200, 07:22:14 UTC) states 5056 offers, 5041 in Portugal and 15 abroad, and carries 10 in its HTML; the next pages go through a form the page posts by script** · 2026-12-10 -->
<!-- witness: the page's own 5056 · 2026-12-10 -->
<!-- route: browser · 5056 · 2026-12-10 -->

**No terms of use found**, 2026-12-10: The one legal link is a privacy page.

**What it is:** Portugal's public employment service (Instituto do Emprego e Formação Profissional), linked from www.iefp.pt. Its rules path answers 404: no rules.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first.

**Traps:**
- **Beyond the first 10, no address was found.** The pager is a button that posts a form: read it in the code before replaying it, or take the tab.
- **`datePosted` is not a publication date**: the offer read says 2026-12-14, in the future, equal to the planned start. `validThrough` 2026-12-30 is usable.
- The employer is «IEFP I.P.» on every offer read: the real one is not shown, and is said so.
- Internships and training have their own categories. **`cat=cv` is a search of people: never opened.**

## The tab of 2026-12-10

**The recipe.** Open the list, read the offers, click «Próximos», or narrow it first with the page's own filters. No sign-in and no
challenge were met. Over plain HTTP only the first 10 are reachable: the pager posts a form.

## Are the offers still open? A sample of 20

Read in a tab on 2026-12-11, 05:55–05:58Z: the list's first two pages, each offer opened with the page's own buttons.

| | Offers |
|---|---:|
| `validThrough` still ahead (17 December 2026 to 31 December 2027) | 20 |
| `validThrough` passed | 0 |
| No closing date | 0 |
| Not a job | 0 |

**A sample of the top of the list, not of the board**: 20 offers in five trades, out of 5 052 stated. Read `validThrough` on each
offer all the same: the list's card does not show it. The total moved from 5 052 to 5 037 during the reading.

**The one offer seen without a planned start (589462363) carried the day of the visit as its `datePosted`**: one more reason
never to take that field for a posting date.

## Why no script turns the pages

Read on 2026-12-10, 20:20:19–20:20:52Z, with plain GETs only; the form was never sent.

- The pager posts the whole search form, to an address that carries a `jsessionid` issued by the server.
- **The form holds a trap field against robots** (`observacoes`, class `iefp-hp`, hidden from a person), and the page loads an
  anti-bot script (`/TSPD/`). A publisher who sets a trap does not want the form sent by a program: it is not replayed.
- In a tab, the page sends its own form on the click. That field is never filled in, and a challenge is a stop.
- The same reading stated 5 065 offers, 10 of them in the HTML.

**Ticket:** #2139 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
