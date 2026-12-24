# Board adapter — JOHDI Suite (`ats.johdisuite.ch`, Switzerland), a Swiss ATS: **`johdi.py` reads the key from the employer's own careers page, then the offers route its JOHDI widget calls**

<!-- verified: 2026-12-23 -->

<!-- hosts: ats.johdisuite.ch -->
<!-- script: johdi.py -->
<!-- countries: CH -->
<!-- terms-read: none-found · https://ats.johdisuite.ch/ · 2026-12-23 -->
<!-- content: measured · **`johdi.py list --page https://hotela.ch/carriere-et-offres-demploi/`, 2026-12-23 12:43:20–12:43:22 UTC, exit 0: 6 offers read** (published 2026-08-28 → 2026-12-22), the route states no count and has no pager · 2026-12-23 -->
<!-- witness: none — the route returns the whole list and states no count; the employer's page showed 7 on the day the issue was opened, 6 on 2026-12-23 · 2026-12-23 -->

**Reported by the owner on 2026-12-23** (#2773), from an employer's careers page that sent spontaneous applications to `ats.johdisuite.ch`. The employer is HOTELA (`https://hotela.ch/carriere-et-offres-demploi/`), named in the owner's answer to Q89 (2026-12-23).

## Rules and terms (2026-12-23)

- **ATS:** `ats.johdisuite.ch/robots.txt` is `User-agent: *` / `Disallow:` (empty), as measured by the owner's session. The root redirects to a login page on `idp.johdisuite.ch` (read 11:42:44Z) that links no terms, no privacy page and no vendor site: `none-found`. No vendor address was composed.
- **Employer HOTELA:** rules `User-agent: *` / `Disallow:` (empty) (12:41:07Z). The root (12:41:12Z) links only `/impressum/` and `/protection-des-donnees/` (12:41:18Z), with no clause on automated access, copying or reuse: `none-found`.
- **Each new employer's terms are read on its own domain before its first run.**

## The route

The employer's careers page carries the widget:

```
<div id="ats-offers" data-locale="fr" data-company-hash-key="eyJ…" data-flow="web">
<script type="module" src="https://ats.johdisuite.ch/widget/js/ats-widget.js">
```

The bundle (12:41:32Z, 155 850 B) builds the route:

```
GET https://ats.johdisuite.ch/api/company/<companyHashKey>/publicationFlows/<flow>/offers/<locale>
```

- **The answer** is a JSON list, with no pager and no count.
- **Each offer** carries `id`, `slug`, `title`, `publication_date`, `contract_type`, `activity_from`/`activity_to`, `city`, `canton`, `work_place`, `sector`, an HTML `introduction`, and a logo.
- **The key** is an opaque, encrypted string (200 characters for HOTELA). **It is read from the employer's page on every run and written nowhere** (the Q78 precedent for a value the client publishes).

## The adapter

```
python3 skills/job-scan/scripts/johdi.py list --page <the employer's careers page> [--limit N]
```

- **Two requests:** the employer's page, then the route. Each is held against its own host's rules.
- **Refused before sending:** a key, flow or locale that is not of the measured shape (exit 7).
- **The record:**
  - `ledger_id` `johdi:<id>`;
  - `url` `<page>#/offer/<id>/<slug>` (the widget's own address, never opened);
  - `title`, `posted`, `contract_type`, `rate` («80-100%»), `place` (the workplace, else the city), `canton`, `sector`;
  - `introduction_chars`: **the length only, the text is never written.**
- **No application form is touched.**
- **Exits:**
  - 2: an HTTP error, no widget on the page, or an answer that is not a JSON list.
  - 6: an offer without its id, slug, title or day.
  - 7: a refused rule, an address that is not an employer's https page, or a widget value of another shape.
  - 8: unreadable rules.
