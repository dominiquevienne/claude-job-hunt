# Board adapter — MarocAnnonces, offres d’emploi (`www.marocannonces.com`, Morocco): the jobs section of a classifieds site — **4 163 notices in its sitemap against 11 378 stated**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.marocannonces.com -->
<!-- script: marocannonces.py -->
<!-- countries: MA -->
<!-- terms-read: personal-use · https://www.marocannonces.com/conditions-utilisation.html · 2026-12-10 -->
<!-- content: measured · **`marocannonces.py list --max-read 60`, exit 0: the sitemap holds 4 163 notices of the section, of 2026-10-11 to 2026-12-10; 60 read, 59 emitted, 1 gone, 1 job seeker not opened; the section states 11 378** · 2026-12-10 -->
<!-- witness: the section's own 11 378 against the sitemap's 4 163: the gap is not explained · 2026-12-10 -->

**What it is:** a Moroccan classifieds site. Only `/categorie/309/Offres-emploi/` is read.

**The terms**, read at 13:48Z: «vous ne pouvez pas reproduire ce site, ou toute partie de ce site, sur un autre serveur […] ou
redistribuer ou divulguer toute information obtenue sur ce site à un tiers». Nothing names automation. The text is not emitted, and
nothing read here is to be published.

```
marocannonces.py list [--max-read N | --full] [--max-age DAYS]
```

- **`validThrough` is 180 days after the posting**, whatever the notice: emitted as `site_valid_through`, it never decides.
- Job seekers, CVs and the other sections share the sitemap and are never opened. A seeker who posts here is told by the address.
- «Confidentiel» is not an employer: null, with `employer_confidential`. Telephones stand in the texts and are declared, never emitted.

**Ticket:** #2215.

**Never:** an account, a CV or a job-seeker section, an application form, a contact.
