# Board adapter — Recruiterflow (ATS, `recruiterflow.com`): the openings of one employer or recruitment agency, shipped as `recruiterflow.py` — **three real accounts read: 80, 7 and 940 openings, each in one page**

<!-- verified: 2026-12-10 -->

<!-- hosts: recruiterflow.com -->
<!-- script: recruiterflow.py -->
<!-- countries: * -->
<!-- terms-read: none-found · https://recruiterflow.com/privacy-policy · 2026-12-10 -->
<!-- content: measured · **`recruiterflow.py list`, 2026-12-10 20:26:23–20:26:33Z, exit 0 three times: `ekkiden` 80 emitted of 80, `rfcareers` 7 of 7, `recruitingfromscratch` 103 of 940 with `--max-age 60`.** `check` on two adverts: one open, one closed under a 200 · 2026-12-10 -->
<!-- closure: both · the list no longer carries a withdrawn advert, and its page answers 200 with «This job does not exist» and no `JobPosting`: advert 7100 of `ekkiden`, read on 2026-12-10 at 20:24:54Z and absent from the list · 2026-12-10 -->
<!-- witness: the page holds the same openings by department, by group and by place, and the three agree: 80, 7 and 940 distinct ids; the site states no total · 2026-12-10 -->

**What it is:** an ATS with a CRM for consulting firms and recruitment agencies. One account at a time,
by the word before `/jobs` in its careers address. **There is no directory**: the user gives the address.

**The terms:** no terms of use were found, on the home page, in the sitemap or in `llms.txt`; the one
legal page read is the privacy policy, on 2026-12-10 at 20:21:23Z.

**The rules:** `Allow: /` for everyone, and for `Claude` and `Anthropic` by name. No delay is written;
2 s between requests is ours.

**The route:** `/<tenant>/jobs` carries every opening in `window.jobsList`, without a second page. No
key, no account, no browser. An advert is `/<tenant>/jobs/<id>`, with a `JobPosting`.

**Commands:** `list --tenant ekkiden [--place Bern] [--max-age 60] [--limit N]`, `ad <url>`, `check <url>`.

**Traps:**

- **A withdrawn advert answers 200** with «This job does not exist». `check` reads the page: the
  `JobPosting` says open, that sentence or a 404 says closed, anything else is `unverified`.
- **Count by id.** The page holds each opening three times, and by place once per town: 1 970 entries
  by place for 940 openings.
- **`details` changes meaning**: the town by department and by group, the department by place.
- **An agency leaves openings in its list for years**: 837 of one account's 940 were last opened more
  than 60 days before, the oldest in July 2021. The run counts them; `--max-age 60` sets them aside.
- `posted` is the day the opening was last opened: a reopened one looks new. No closing date is written.
- **An agency recruits for clients it does not name**: `employer` is the account's own name. Some
  accounts write their own page title, and `employer` is then empty.
- Places are free text: «Genève» and «Geneva» are both used. `--place` ignores accents, not languages.

**Ticket:** #2195 (adapter).

**Never:** an account, an application, a contact.
