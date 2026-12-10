# Board adapter — Caducee.net, annonces médicales (`www.caducee.net`, France): medical classifieds — **2 483 emitted from its 11 job sections**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.caducee.net -->
<!-- script: caducee.py -->
<!-- countries: FR -->
<!-- terms-read: no-clause · https://www.caducee.net/mentions.asp · 2026-12-10 -->
<!-- content: measured · **`caducee.py list`, 2026-12-10 13:12 UTC, exit 0: 126 pages read in 11 sections, 3 403 distinct notices, 2 483 emitted, 233 posted more than 60 days before, 687 small ads without a date** · 2026-12-10 -->
<!-- witness: the 11 sections state 11 057 notices in all, of every age; the run stops each section at 60 days, so the two counts are not comparable · 2026-12-10 -->

**What it is:** A French medical news site with classifieds, in no card and no issue before. Issue #2183.

**The route.** One list per section, `/annonces-medicales/emploi-<section>/`, 30 notices a page, and the pager it writes. `--section infirmier`, repeatable, reads only the sections asked for.

**Two kinds of notice share a section.** Employers' notices carry «dd/mm/yyyy - title (employer town)»: they are emitted. Practitioners' own small ads carry no date: replacements sought, patient bases for sale, people looking for work. They are counted and never emitted.

**No page per notice.** The row's address is the section's anchor, as the site writes it. `/annonces-medicales/contact.php`, the form that writes to the advertiser, is never asked.

**Dates.** No closing date is written. A notice posted more than 60 days ago is set aside, and a section stops after a page on which every dated notice is older.

**Never emitted:** the text, which is in the list and names people with their telephones.

**Overlap.** Many notices lead to `softy.pro`, which `softy.md` covers: never add the two counts.

**Not read:** the sections on premises, practices, equipment and job demands.

**What the terms say.** Read on 2026-12-10 at `www.caducee.net/mentions.asp`: nothing about robots, only «Tous droits réservés».
