# Board adapter — Legejobber (`www.legejobber.no`, Norway): shipped as `legejobber.py` — **the doctors' board: 222 adverts in the active list, each opened once; the page's own deadline decides, not `validThrough`; premises set aside, locum requests counted apart**

<!-- verified: 2026-12-10 -->

<!-- hosts: www.legejobber.no -->
<!-- script: legejobber.py -->
<!-- countries: NO -->
<!-- terms-read: none-found · https://www.legejobber.no/Om-legejobber/ · 2026-12-10 -->
<!-- content: measured · **`legejobber.py list`, 2026-12-10 08:26:14–08:33:40Z, exit 0: 222 adverts in the active list, 222 opened; 217 emitted (200 jobs, 17 locum requests) + 2 offers of premises + 0 past the deadline + 3 «Snarest» older than 60 days + 0 unread** · 2026-12-10 -->
<!-- witness: none — the board states no total; the links of the one-page active list are counted, and each one is emitted, set aside or named · 2026-12-10 -->

**What it is:** the doctors' job board of Tidsskrift for Den norske legeforening, the Norwegian Medical
Association's journal.

**The rules:** `robots.txt` (2026-12-10 08:16:14Z) has one group, `*`, which refuses `/admin` and `/epi`. We
present ourselves as Claude-User. No `Crawl-delay`: 2 s between requests.

**The route:** `/aktive-annonser/` links every active advert on one page: 222 at 08:16Z, where the measurement of
07:27Z had counted 216. Each advert is opened once. The declared sitemap also keeps expired adverts, so it is not
read.

**The closing date is the page's «Søknadsfrist».** The JSON-LD's `validThrough` is something else: exactly three
days after the deadline on all 203 emitted adverts whose page gives a day, and two days after the *posting* on the
14 whose page says «Snarest» (as soon as possible). Believed, it would have closed those 14, which the board still
lists as active. `closes` is the page's day; with «Snarest» it is null and `--max-age` decides (60 days by
default, strict). `valid_through` keeps the JSON-LD's date.

**What is counted apart:**
- **Premises** (category «Ledige lokaler», 2): rooms offered to a doctor who brings a practice. Not a job, never
  emitted. The category decides, not the title: one of the two is titled «Fastlege eller avtalespesialist».
- **Locum requests** (category «Vikariat i privat praksis», 17): a practice needs a doctor from one day to
  another. They are emitted with `kind: locum`, `starts` and `ends`. 16 name «Legejobber API» as their
  employer in the JSON-LD; that is the tool, so `employer` is null and `workplace` names the practice. A request
  whose period is over is counted, not emitted.

**The country is the advert's own.** One advert of the 217 is in Iceland (`country: IS`). The header declares
Norway only.

**The record:** id, address, title, category, specialities, employer, workplace, place, postal code, region,
contract, share of full time, start, end, posting and closing dates. Four adverts name «Legejobber» as the
employer: the board recruits for someone else there, and `workplace` says for whom.

**Never:** an account, a doctor's profile, the alerts, the advert's text, the contact card (name, phone, e-mail),
the application link, which is often a `mailto:`.
