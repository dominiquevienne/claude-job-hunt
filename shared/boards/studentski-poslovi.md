# Board adapter — Studentski-poslovi.hr (`studentski-poslovi.hr`, Croatia): shipped as `studentski_poslovi.py` — **student jobs, read from the declared sitemap; filtered by town and word before anything is opened**

<!-- verified: 2026-12-10 -->

<!-- hosts: studentski-poslovi.hr -->
<!-- script: studentski_poslovi.py -->
<!-- countries: HR -->
<!-- terms-read: personal-use · https://studentski-poslovi.hr/uvjeti · 2026-12-10 -->
<!-- content: measured · **`studentski_poslovi.py list --town Zadar`, 2026-12-10 20:14:36–20:18:36Z, exit 0: the sitemap names 561 adverts, 18 of them in Zadar; 24 opened (those 18, and 6 whose address names no town), 18 emitted, 6 in another town, 0 past their last day, 0 unread.** Every field was filled on the 18 · 2026-12-10 -->
<!-- witness: the home page stated 505 active adverts at 08:37Z and the sitemap named 561 at 20:13Z: the gap is not explained; for Zagreb, the site's list stated 315 and the sitemap's addresses name 309 · 2026-12-10 -->

**What it is:** a Croatian board for student jobs, run by the trade Croobo. **These jobs need a student's contract**:
every row says `contract: student`.

**The rules:** `robots.txt` asks for **10 s between two requests** and refuses the search (`/pretraga`), `/api/`,
`/svida-mi-se/` and the accounts. The sitemap it declares and the adverts are outside the refusal. The search is never
asked, tab included. We present ourselves as Claude-User.

**The terms:** <https://studentski-poslovi.hr/uvjeti>, read in full on 2026-12-10. No clause names robots or automated
reading. Article 12 forbids copying the site's content, in whole or in part, without written consent, and article 10
names commercial use and republishing. So the row keeps the link, an identifier and the fields that are scored, never
the text.

**The route:** the sitemap gives each advert's address, `/posao/<title>-<town>-<number>`, and the list of towns. On
2026-12-10, 555 of the 561 addresses ended with a known town. `--town` and `--word` are answered from the addresses;
only what is kept is opened, for its `JobPosting`. An advert whose address names no town is opened too, and its own town
decides.

**The size of a run:** 60 adverts by default, newest first, about ten minutes. The whole board would take an hour and a
half: **give a town or a word.** Zagreb alone holds more than half of it.

**What is emitted:** title, employer, town, posting day, last day, hourly pay. An advert past its last day is counted
and left out.

**Never emitted:** the text, the street, the contact (the page prints e-mails), and anything from an account or a
student's CV.
