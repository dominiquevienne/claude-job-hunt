# Board adapter — ResearchJobs.cz (`www.researchjobs.cz`, Czechia): shipped as `researchjobs_cz.py` — **a research and university board read whole from its declared sitemap, 5 s between requests: 204 open adverts of 234, doctoral positions and internships counted apart**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.researchjobs.cz -->
<!-- script: researchjobs_cz.py -->
<!-- countries: CZ -->
<!-- terms-read: none-found · https://www.researchjobs.cz/o-nas/zobrazovani-exporty-inzeratu/ · 2026-12-10 -->
<!-- content: measured · **`researchjobs_cz.py list`, 2026-12-10 12:56:35–13:16:13Z, exit 0: the sitemap names 234 adverts, 234 opened, 0 unread; 204 emitted (129 posts, 73 doctoral positions, 2 internships), 202 of them with a closing date; set aside: 30 without one and older than 60 days, 0 past their closing date** · 2026-12-10 -->
<!-- witness: the sitemap's own 234 `/job/` addresses, each opened; the list page states no total · 2026-12-10 -->

**No terms of use found**, 2026-12-10 at 18:24Z: No terms for readers. This page lists the sites that show its adverts and says such exports are agreed one by one: whoever wants to republish asks first.

**What it is:** the Czech board of research, university and academy posts.

**The rules:** `robots.txt` refuses ClaudeBot by name and does not name Claude-User, which falls under `*`:
`Crawl-delay: 5`, with `/jm-ajax/`, `/wp-admin/admin-ajax.php`, `/listings/` and `?share=` refused. We present
ourselves as Claude-User, 5 s between requests, and ask none of the four.

**The route:** the list page is filled by the refused AJAX call and holds 4 adverts in its HTML. The declared
`sitemap.xml` names `sitemap-1.xml`, which holds 234 `/job/<slug>/` addresses among the site's pages. Each is
opened once: about 20 minutes, the default. The site's other lists (theses under `/dizertacni-prace/`, offers from
Slovakia, France and the CNRS) are not asked.

**The sitemap keeps old adverts.** 32 of the 234 state no closing date: two are of 2016 and 2020, and the other 30
are one institute's student internships posted from May on. They are judged by `--max-age` (60 days by default,
strict): 2 were recent enough and 30 were counted. No advert of the sitemap was past a closing date it states. One that states a closing date is emitted until that day, whatever its age.

**Doctoral positions and internships are counted apart**, under `kind`. The board files an advert under its own
types («Dizertace», «Stáž»), and the title is read when it does not. The type matters: 53 of the 73 doctoral
adverts have a title that does not say PhD («Lipid Nanoparticles in Drug Delivery»). On the page such an advert
often shows «Plný úvazek» (full time) and nothing else. No grant was found among the 234 titles.

**An advert's `identifier` can name another advert.** A copied advert keeps the address of the one it was copied
from (25243 names `dishevelled-internal-affairs-in-wnt-signaling`). So the id is the page's own article number,
and the posting is accepted when its title is the page's heading.

**The same vacancy is often published twice**, in Czech and in English («Ředitel/ředitelka pro Fyzikální ústav» and
«Director of the Institute of Physics»): two adverts, two ids, two rows. Nothing on the page links them, so the
number of rows is not a number of vacancies.

**The record:** id, title, employer, region, fields of science (empty on 25 of 234), the employment shown, `kind`, both
dates. The country is written by the posting or read from its region, one of the fourteen of Czechia. The text is
never emitted: it names people and their addresses. Nor are the employer's links.
