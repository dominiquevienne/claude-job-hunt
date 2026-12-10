# Board adapter — Emploi Dakar (`www.emploidakar.com`, Senegal): the advert sitemap its rules declare, then each advert's own `JobPosting` — shipped as `emploidakar.py`, **267 in the sitemap, 266 open adverts emitted on 2026-12-10**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.emploidakar.com, emploidakar.com -->
<!-- script: emploidakar.py -->
<!-- countries: SN -->
<!-- terms-read: personal-use · https://www.emploidakar.com/conditions-generales-dutilisation-cgu/ · 2026-12-10 -->
<!-- content: measured · **`emploidakar.py list`, 2026-12-10 07:33:47–07:43:06Z, exit 0: 267 in the sitemap, 266 emitted; 0 closed, 0 without a closing date, 0 tenders, 0 scholarships, 1 course for sale set aside, 0 not read.** Closing dates 2026-12-10 → 2027-01-18, posted 2026-11-11 → 2026-12-09 · 2026-12-10 -->
<!-- witness: none but the sitemap — the board states no total of its own; every one of its 267 addresses was read · 2026-12-10 -->

**The rules:** `*` refuses `/wp-admin/`, `/wp-includes/`, `/resume/`, `/CV/` and the applications'
uploads. None is asked. They declare `job_listing-sitemap.xml`. No `Crawl-delay`: 2 s are ours, so a run
takes about nine minutes.

**The route:** the sitemap, then each `/offre-demploi/<slug>/`, whose `JobPosting` gives title, employer,
place, dates and contract. The list page `/offres-demploi-au-senegal/` is empty in the HTML: an AJAX call
fills it, and that call is never made. The alert form, its nonce, and the pages to post an offer or a CV
are never used.

**What is emitted:** an advert whose closing day is today or later. All 267 wrote one that day; without it,
only an advert posted at most 60 days ago would be emitted (`--max-age N`). Set aside by title and counted:
calls for tenders, scholarships, and courses for sale («Formations et Certifications Humanitaires…»). «Appel
à candidatures» is how a job is advertised here, so it is kept. The test is on the title alone: a tender
with an ordinary job title would pass.

**The country is read, never stamped.** It is SN when the written place ends on Senegal or Dakar. On 15 of
the 266 it ends on neither («Sacré-Cœur 3», «Sindia», «Télétravail»): `country` is null and the run lists
them. A null country is not a job abroad.

**The record:** the text of the advert is counted, never copied. The employer's links are not carried.

The same offer can be on GoAfrica, Africarrières or Talent.com: nothing is merged, because no shared
identifier is established.
