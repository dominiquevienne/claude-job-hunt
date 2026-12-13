# Board measurement — InfoJobs Brasil (`www.infojobs.com.br`): 403 to our client on the rules file and on the root; the rules are unread, so nothing further is probed

<!-- verified: 2026-12-08 -->

<!-- hosts: www.infojobs.com.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- terms-read: forbids-automation · https://www.infojobs.com.br/legal/aviso-legal-para-candidatos__15727.aspx · 2026-12-13 -->
<!-- terms: forbids-automation · candidates' legal notice: «Robot/Crawler» · 2026-12-13 -->
<!-- content: indeterminate · `/robots.txt` 403, 9 361 B (21:08:20Z), md5 `b4d430eef0870e6caaef966170b33157`; `/` 403, 9 324 B (21:15:50Z), md5 `e7ef43fee9c1b2d28f0e524aefe83161` — two refusal bodies of nearly the same size and different prints, a page that varies (not kept: the tool keeps no refusal body). No vendor header · 2026-12-08 -->
<!-- witness: none read · 2026-12-08 -->
<!-- route: none · not feasible, bound 2 (an antirobot is never got past): the browser tab on `/` (21:19–21:21Z) shows an interstitial titled «Azure WAF», checking the browser; our client gets 403 on the rules file and the root · 2026-12-08 -->

A missed read of `robots.txt` means no rules, `certain: False` (#283). The root refused too.
**Browser route, 2026-12-08 21:19–21:21Z** (pilot's order: a `robots.txt` unreadable in 403 means no
rules, #283, so the tab is permitted; stop at any interstitial): `/` in the tab shows a page titled
**«Azure WAF»**, «checking your browser». **That's an antirobot interstitial: stopped there**,
nothing clicked. The varying refusal body was that challenge. Antirobots are never got past, so
this host stays closed to every route as long as it shows one.

## Refused in writing by the publisher

The publisher refuses automated access in its «Aviso Legal para Candidatos»:

> «cópias mediante tecnologias de buscador tipo "Robot/Crawler" não são necessárias para a correta utilização dos serviços do Website, de modo que estão expressamente proibidas»

In English: copies made with search-engine technology such as a robot or crawler are not needed to use the site and are expressly forbidden.

<https://www.infojobs.com.br/legal/aviso-legal-para-candidatos__15727.aspx>, read 2026-12-13 in a tab. No sum of money is named.

The section «Ferramentas de Inteligência Artificial» of the same notice governs the AI tools the site offers its users; it
says nothing about reading the site.

**Off by default.** A tab that Claude drives is automation too. Until the user writes `boards.infojobs-br.terms_acknowledged: true`
in their own `config.yml` (`shared/setup.md` 5j), no tab is opened on this board and the scan report names it as not read,
with the clause. With the line it is read as before, in the user's name. The refusal stands either way. What follows was
measured before the clause was read (#2273).
