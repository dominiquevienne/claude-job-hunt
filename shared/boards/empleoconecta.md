# Board adapter — EmpleoConecta (`empleoconecta.hn`, Honduras): the job board of the COHEP, the council of private enterprise, shipped as `empleoconecta.py` — **76 adverts of the last 60 days, out of 646 that go back to June 2024**

<!-- verified: 2026-12-10 -->

<!-- hosts: empleoconecta.hn -->
<!-- script: empleoconecta.py -->
<!-- countries: HN -->
<!-- terms-read: none-found · https://empleoconecta.hn/ · 2026-12-10 -->
<!-- content: measured · **`empleoconecta.py list`, 2026-12-10 20:01:30–20:01:34Z, exit 0: 646 posts stated, 77 read newest first, 76 emitted, the walk stopped at the first one posted more than 60 days ago** · 2026-12-10 -->
<!-- witness: the 646 WordPress states, against 647 addresses in `post-sitemap.xml`, one of them the blog's own page · 2026-12-10 -->

**What it is:** the board of the Consejo Hondureño de la Empresa Privada, named by El Heraldo and Radio
América.

**No terms of use found**, 2026-12-10: the home page links none. `robots.txt` refuses nothing. 2 s
between requests is ours.

**The route:** the WordPress address the page itself declares, posts newest first, 100 a page, then one
request for the towns, which are the categories. The pager of the home page is dead over HTTP.

**Only six fields are asked for**: id, date, address, title, categories and the name each advert shows.
The employers are the site's user accounts, so the whole record and the list of users are never
requested. Keep it so in any change to the script.

**Traps:**

- **No closing date, and nothing is taken down.** The age decides: 60 days, `--max-age` to change it.
  An advert emitted is recent; that it is still open is not established.
- Three of the 76 are posted by «Empleo Conecta» itself for an employer it does not name: `employer` is
  None.
- An advert can name several towns: `places` is a list.
- **The text of the advert and the form live on `www.careers-page.com/cohep`**, which the script does
  not ask. That page stated «1782 Puestos vacantes» on 2026-12-10 at 07:24:22Z; the gap with 646 is not
  explained.

**Never:** an account, a CV or a job-seeker section, a contact.
