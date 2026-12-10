# Board adapter — Ethiojobs (`ethiojobs.net`, Ethiopia): a national job board — shipped as `ethiojobs.py`: `/jobs?page=N` as the page writes it, read from its `__NEXT_DATA__` — **1 458 emitted against «total 1458», equal**; the page's `token` is never read

<!-- verified: 2026-12-09 -->

<!-- hosts: ethiojobs.net -->
<!-- script: ethiojobs.py -->
<!-- countries: ET -->
<!-- terms-read: none-found · https://ethiojobs.net/ · 2026-12-10 -->
<!-- content: measured · **`ethiojobs.py list`, 2026-12-09 16:25:58–16:30:02Z, exit 0: 122 pages of 122 (`pageProps.jobs.meta.lastPage`), 0 unread, 1 458 distinct read, 0 repeated, 0 past `date_expiry`, 1 458 emitted against `meta.total` 1458 — equal.** ab's measurement of 15:45:42Z is kept below (its `last_page`/`per_page` are the names in the `initialState` copy; `pageProps.jobs.meta` names them `lastPage`/`itemsPerPage`). · 2026-12-09 -->
<!-- witness: the board's own `meta.total` (1458) · 2026-12-09 -->

**Not Ezega:** `ezega.md` covers Ezega's «EthioJobs» pages. This is `ethiojobs.net`, a separate host.

**The route:** `/jobs?page=N` as the page writes it, read as HTML or from that page's own
`__NEXT_DATA__`. `pageProps` also carries a `token` (399 characters). **It is never read or sent**,
and no API call is made with it.

## Shipped 2026-12-09 (#1980): `ethiojobs.py`

**The route.** `/jobs`, then `/jobs?page=N`: the form the page writes, checked on page 1 before
any page beyond it is asked, up to `pageProps.jobs.meta.lastPage`. If `lastPage` is missing, the
run stops instead of ending after page 1. **Only `pageProps.jobs` is read.** The page's `token`
beside it is never read or sent, and the adapter never calls `api.ethiojobs.net`; a test asserts
both.

**The record:** the slug (the stable identifier; the entry's `id` is an encrypted blob), title,
company name, place (`state`), `location_type`, published and expiry dates, and the page's own
`/job/<slug>` URL. **Only `KEEP` leaves** (#75): the description, the application e-mail and
form, and the company's contacts are never emitted. An advert past its `date_expiry` is not
emitted. 2 s between requests.

