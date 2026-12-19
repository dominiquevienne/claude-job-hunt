# Board adapter — MyWork (Vietnam): reopened by the 2026-09-07 doctrine, and the transport refuses the client with a static 403 — and it redirects into Việc Làm 24h

<!-- verified: 2026-09-13 -->

<!-- hosts: mywork.com.vn, www.mywork.com.vn -->
<!-- script: none -->
<!-- countries: VN -->
<!-- terms-read: unreadable · https://mywork.com.vn/ · 2026-12-19 -->
<!-- content: measured · **redirects to `vieclam24h.vn`** — `/tim-viec-lam` lands on `https://vieclam24h.vn/?redirect_from=mw&…&utm_campaign=merge`, «Tìm việc làm nhanh, tuyển dụng hiệu quả tại Việc Làm 24h», a board this repository already covers (`vieclam24h.md`); the campaign parameter says «merge»; the rules as on the 12th — `ClaudeBot` refused, `*` open, the 2026-09-07 doctrine and #230 · 2026-09-13 -->
<!-- witness: the redirect's own query string — `redirect_from=mw`, `utm_campaign=merge` — read from the tab's address bar · 2026-09-13 -->
<!-- route: none · mywork.com.vn redirects to vieclam24h.vn with utm_campaign=merge — the board was merged into one already covered; nothing of its own to read · 2026-09-13 -->

**Measured 2026-09-13 at 10:22:31Z UTC for #233, lot 8 — a measurement of the
transport, not a decision about the host.** Every fetch under the declared
identity, the guard on the exact path first, by `bin/fetch-body.py
--allow-refusal` — the four records carry the status, the bytes, the md5 and
the `cf-ray` that answered.

## The rules — reopened by the doctrine of 2026-09-07 and by #230

```
robots.txt      read twice, certain: True, 1836 B, md5 c6370d4bc025 both times — `User-agent: ClaudeBot / Disallow: /`, `*` open
Crawl-delay     **none written** — `mywork.com.vn`, read twice 2026-11-02 (#907), 2 676 B, md5 27b458791ef0 both times; the 1836 B / c6370d4bc025 above is the 2026-09 reading and the vendor file has CHANGED since — the card keeps it, a correction cites what it corrects
identity("/")   http, claude-user      <- the group naming ClaudeBot does not bind Claude-User (owner, 2026-09-07)
verdict()       sweep True, sweep_token claude-user   <- since #230 (2026-09-11)
allowed("/")    True
```

*The file is Cloudflare's managed content block, byte for byte — the
`Content-Signal` preamble and nine named crawlers refused, `ClaudeBot` among
them — with not one line of the operator's own.* Before the decision this
host was read as closed by name; the decision reopened it on paper, and this
card is the first time its transport was asked under the permitted token.

## The transport — a static 403, the provider default

```
GET https://mywork.com.vn/                  403, 25 B, md5 9ccabba20b9f    (10:22:31Z)
GET https://mywork.com.vn/                  403, 25 B, md5 9ccabba20b9f    (second fetch)
GET https://mywork.com.vn/tim-viec-lam     403, 25 B, md5 9ccabba20b9f    (10:23:41Z)
GET https://mywork.com.vn/tim-viec-lam     403, 25 B, md5 9ccabba20b9f    (second fetch)
```

**Same size, same md5 on four fetches, root and listing alike — a static
body, and it is the 25-byte default served by the same provider on unrelated
hosts** (`www.jobstore.com`, `www.hays.fr`, `kariera.mk`, `www.tala-com.com`,
`sptojobslink.com`, and the five of lot 1: the same bytes,
`9ccabba20b9f4ec7d18bd6644579e5bf`). *A body shared between unrelated
hosts is a provider default, not a page anyone wrote for this host.* **The
rules permit and the transport refuses the client: family (1) of #222 — the
case where a browser is legitimate** (#66: it changes the layer, not the
permission). Not measured here: this session has no browser instrument; an
OPEN under a real browser would make this host a candidate for a browser
adapter, and that is the pilot's to assign.

## 2026-09-13 10:59 UTC — the browser route: a redirect into a board already covered (#222)

```
navigate /tim-viec-lam     -> https://vieclam24h.vn/?redirect_from=mw&role=2&utm_source=mw&utm_medium=redirect&utm_campaign=merge
                              «Tìm việc làm nhanh, tuyển dụng hiệu quả tại Việc Làm 24h» · «Hơn 18.000 việc làm mới mỗi ngày»
```

**MyWork was merged into Việc Làm 24h, and the redirect says so in its
own parameters.** `vieclam24h.md` is the card and its adapter the route;
this host has nothing of its own to count. `route: none` for that
reason — not a refusal, not an absence: a move.

## What this card is, and is not

- **Not a verdict that the host is closed** — the owner's decision, on his
  express validation (rule of 2026-09-08). Recorded: one client, one day, two
  fetches each of the root and a listing path, a static refusal.
- **No script, no configuration.** A user with a URL from this host can hand
  it to `cover-letter`; whether that page is served to a browser is not
  established here.
- **Not an AfricaWork host**; the 25-byte refusal is the provider default shared with every static host of #233 — **the body says who fronts the site, not who runs it.** One of three Vietnamese hosts of #233 — `topdev.vn` answers 200 and `careerlink.vn` a Turnstile in the same minute: the rules file predicts nothing about the transport.

## The terms of use have not been read

Not read (2026-12-13, #2273), one attempt: HTTP answered 403 to this project, and the tab showed Cloudflare's «Attention Required!» page. Nothing was clicked. Not read is not forbidden.

## Terms of use (read 2026-12-19, #2273)

The root answered **403** to `bin/fetch-body.py` (5 688 B, 09:18:15Z, recorded without its body), and a tab showed Cloudflare's «Attention Required! — Sorry, you have been blocked» (403); nothing was clicked, and the refusal is not asked again. The card's own reading stands: the board was merged into vieclam24h.vn, whose card carries its own terms.
