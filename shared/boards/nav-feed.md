# Board adapter — NAV's job-vacancy feed (`pam-stilling-feed.nav.no`, Norway): the official API NAV offers for its adverts — **`nav_feed.py`, with the user's own token; not yet called: no token**

<!-- verified: 2026-12-24 -->

<!-- hosts: pam-stilling-feed.nav.no -->
<!-- script: nav_feed.py -->
<!-- countries: NO -->
<!-- terms-read: no-clause · https://arbeidsplassen.nav.no/vilkar-api · 2026-12-24 -->
<!-- content: indeterminate · **the feed has not been called: it needs the user's own token, and none exists here; the shapes come from NAV's public documentation (navikt.github.io/pam-stilling-feed, read 2026-12-10 and 2026-12-24 08:36:46Z)** · 2026-12-24 -->

**What it is:** NAV, Norway's public employment service, publishes its job adverts through an official feed: «Anyone can use this API free of charge, but by doing so you agree to the terms of use». It holds adverts registered at NAV and those received from third parties and recruitment systems; **adverts from Finn.no are not included**. It is the route NAV offers, and the way back for `arbeidsplassen.py`, whose website route is off since 2026-12-10 (the website's terms forbid robots, #2273).

**`nav_feed.py list [--since YYYY-MM-DD] [--pages N] [--limit N]`** walks the feed. It starts with `If-Modified-Since` 183 days back, because an advert is never active for more than six months (the documentation), then follows each page's `next_url` until it is null or `--pages` (200).
- Each change to an advert is a new item; the **last** state of each uuid is kept.
- The active adverts are emitted. **The inactive ones are counted and named in the last line**, so a ledger can drop them, as NAV's terms require.
- **The feed states no total, and none is invented.**

**`nav_feed.py ad --details <address>`** reads one advert's details from the `details` address a `list` row gives (the item's own `url` on the feed host; no address is composed).

**The record:**
- `list`: uuid, title, employer, municipality, last change, status, and the advert's address on arbeidsplassen.no (`/stillinger/stilling/<uuid>`, **printed, never fetched**). The `ledger_id` is `arbeidsplassen:<uuid>`, the key `arbeidsplassen.py` already uses, so rows match.
- `ad`: title, employer and organisation number, work places (street address dropped), published, expires, application due, engagement type, extent, sector, positions, start, occupations, source system, application link, description.
- **`contactList` (names, e-mails, telephones) is never emitted.** It is named in `withheld_fields`, and `contacts_withheld` is set.

## The token is the user's

Every request carries `Authorization: Bearer <token>`. The script reads it from `NAV_FEED_TOKEN` or `~/.nav.env` (chmod 600), and never prints, logs or records it.

**Asking NAV for a private token is the user's own act.** Per the documentation, the user e-mails nav.team.arbeidsplassen@nav.no with an identifier, a contact e-mail, a telephone number, a contact person, and a written acceptance of the terms below. Without a token, the run says so and sends nothing (exit 7).

**NAV's public experiment token is never used:** it rotates at irregular intervals, it is meant for experiments, and it is NAV's, not the user's.

## Terms of use

<https://arbeidsplassen.nav.no/vilkar-api> («Vilkår for bruk av API for stillingsannonsar»), read 2026-12-24 at 08:36:15Z, one request under a pilot's lift (that host is otherwise paused):

> «Alle kan bruke tenesta. Tenesta er kostnadsfri og blir levert av Nav. Nav sikrar seg retten til å stoppe tilgang ved feil bruk av tenesta.»

> «Konsumenter av APIet har rett til å republisere og vise mottekne jobbannonsar på sine tenester, og/eller bruke dei til statistiske/analytiske formål.»

No clause forbids automated access; the feed exists for it. **The consumer's obligations**, each answered here:
- **Remove an advert as soon as it is inactive or deleted at NAV:** `list` names the inactive ones, and `ad` says so when an advert is inactive.
- **Update an advert when it changes:** the last state of each uuid wins.
- **The apply button deep-links to the source:** the `application_url` is the source's own.
- **Treat the personal data in the adverts lawfully** (personopplysningslova): contacts are never emitted, and the street address is dropped.

**The guard is asked for `claude-user` on the feed host before each request**, like every adapter here; a refusal stops the run (7), an unreadable answer too (8). **This script talks to `pam-stilling-feed.nav.no` only.** Only `/api/v1/feed`, its pages and its entries are ever asked: no query string, no `..`, and not the public-token endpoint. **`arbeidsplassen.nav.no` is never asked anything** (the pilot's condition of 2026-12-24), and a test pins both.

**Traps:**
- A stopped advert (not merely expired) is masked in the feed: title, employer and contacts are removed. An active row with no title is not emitted.
- The old `pam-public-feed` was closed on 1 May 2025.

**Ticket:** #2307 (adapter).

**Never:** a token created on the user's behalf, the public experiment token, a contact, arbeidsplassen.nav.no.
