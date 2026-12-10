# Board measurement — EmpleoConecta, COHEP (`empleoconecta.hn`, Honduras): the private-sector council's job board — **«1782 Puestos vacantes» on the page it feeds from, 10 a page, plain HTTP**

<!-- verified: 2026-12-10 -->

<!-- hosts: empleoconecta.hn, www.careers-page.com -->
<!-- script: none -->
<!-- countries: HN -->
<!-- terms-read: none-found · https://empleoconecta.hn/ · 2026-12-10 -->
<!-- content: measured · **`www.careers-page.com/cohep` (200, 07:24:22 UTC) states «1782 Puestos vacantes» and gives 10 adverts; its `?page=2` gives 10 others, none in common. `empleoconecta.hn` shows the same stock with the employer and the date, 12 on the home page** · 2026-12-10 -->
<!-- witness: the page's own 1782; the home pager of empleoconecta.hn would reach 54 × 12 = 648 at most, unexplained · 2026-12-10 -->

**No terms of use found**, 2026-12-10: The home page links no terms.

**What it is:** EmpleoConecta is the board of the COHEP (Honduran Council of Private Enterprise), named by El Heraldo and Radio América. Its adverts live on Manatal's `careers-page.com`.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **Two halves of one advert**: careers-page.com has the description and no employer or date; empleoconecta.hn has the employer, the cities and the publication date.
- **The home pager is dead over HTTP**: pages 1, 2 and 54 of empleoconecta.hn return the same 12 adverts. City archives do turn, and one advert sits in several cities.
- **No closing date anywhere.** Whether old adverts are removed is not established: give the age.
- Manatal serves many employers under the same shape. That is a separate question, not measured.

**Ticket:** #2134 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
