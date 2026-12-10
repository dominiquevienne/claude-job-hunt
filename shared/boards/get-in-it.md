# Board measurement — get in IT (`www.get-in-it.de`, Germany): an IT board for beginners — **3 623 adverts counted by its own page data, 1 237 of them in its sitemap, 39 in the list's HTML**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.get-in-it.de -->
<!-- script: none -->
<!-- countries: DE -->
<!-- terms-read: forbids-automation · https://www.get-in-it.de/nutzungsbedingungen · 2026-12-10 -->
<!-- content: measured · **`sitemap.xml` (200, 07:26:48 UTC) holds 1 237 advert addresses `/jobsuche/p<id>`; `/jobsuche` carries 39 in its HTML, with a counter that says «0 IT-Jobs gefunden» until its script runs** · 2026-12-10 -->
<!-- witness: `jobsCount: 3623` in the data the page `/jobsuche` carries (08:18:47Z); the sitemap's 1 237 is a part of it · 2026-12-10 -->

**What it is:** A German board for IT starters.

**Read** by `bin/fetch-body.py` as Claude-User on 2026-12-10, the guard on each path first. No tab was opened.

**Traps:**
- **The counter's zero is not a zero**: it is filled by script. The data in the same HTML (`__NEXT_DATA__`)
  says `jobsCount: 3623`.
- **The sitemap is not the board**: 1 237 adverts, about a third. Of the 39 the list shows, 15 are in it and
  24 are not.
- «Mehr anzeigen» has no address.
- `JobPosting` with `datePosted`; **no `validThrough`** on the three adverts read (p759, p309372, p315849). Internships and dual studies are mixed in: count them apart.

**No script: the terms of use forbid automated queries.** `/nutzungsbedingungen` (200, read 2026-12-10
08:19:44Z; the page is dated «Stand: 25. Mai 2018»), § 10 (3):

> «Das Kopieren, Herunterladen, Verbreiten und Vertreiben sowie Speichern von Inhalten des Internetangebots von
> get in IT ist – mit Ausnahme des Cachens im Rahmen des Besuchs der Website – ohne deren ausdrückliche
> Einwilligung nicht gestattet. Eine automatisierte Abfrage der Website ist ohne ausdrückliche Einwilligung von
> get in IT in jeglicher Form unzulässig. Dies gilt nicht für allgemeine Suchmaschinen sowie für
> Jobsuchmaschinen.»

*The reading* (`shared/reading-terms.md`): it names the automated query itself, «in any form», so it binds. It
exempts general search engines and job search engines. A tool one candidate starts is not plainly either, and
that file says a strained reading takes the restrictive answer. `robots.txt` leaves the adverts open. **Four
pages were still fetched after that clause had been served**, because they were queued in the same command
(`/it-jobs-berlin`, `/it-trainee-berlin`, `/berufsfelder`, `/staedte`, 08:19:46Z to 08:19:54Z); nothing since. What would open it: the publisher's consent, or the owner's
decision (that the exemption covers us, or a browser route with a disclaimer as on `trabajopolis.md`, #428).

**Ticket:** #2145 (adapter).

**Never:** an account, a CV or a job-seeker section, a contact.
