# Board adapter — ReKrute (`www.rekrute.com`, Morocco): Morocco's general private board — **1 976 offers in its sitemap; its search is refused to us and not read**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.rekrute.com -->
<!-- script: rekrute.py -->
<!-- countries: MA TN -->
<!-- terms-read: personal-use · https://www.rekrute.com/mentions-legales.html · 2026-12-10 -->
<!-- content: measured · **`rekrute.py list --max-read 60`, exit 0: 60 of 1 976 offers read, 60 emitted, 58 in Morocco and 2 in Tunisia, every closing date still ahead** · 2026-12-10 -->
<!-- witness: the sitemap alone. An earlier measurement of the day read 1 991 on `/en/offres.html`, a page this script does not ask for (see the rules) · 2026-12-10 -->

**What it is:** a Moroccan board that also carries offers in other African countries.

**The rules:** `robots.txt` names `Claude-User`, opens `/` and refuses `/fr/offres.html` and `/offres.html`, the search. The English
search, `/en/offres.html`, is not on the list. It is the same page in another language, so it is left alone too.

**The terms**, read at 13:48Z: «ReKrute ne vous concède qu'une autorisation de visualisation de son contenu à titre personnel et privé
[…] à l'exclusion de toute visualisation ou diffusion publique.» Nothing names automation. The text of an offer is not emitted.

```
rekrute.py list [--max-read N | --full] [--country ISO2] [--max-age DAYS]
```

- Every `lastmod` is the day of the read: the number in the address gives the order. The default reads the 200 newest.
- **Read the place**: `country` comes from the offer. `--country MA` counts the others.
- Spontaneous applications are `kind: general_application`. A «Confidential» employer is null.

**Ticket:** #2213.

**Never:** an account, a CV or a job-seeker section, an application form, a contact.
