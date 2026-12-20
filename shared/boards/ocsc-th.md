# Board measurement — Office of the Civil Service Commission, job portal (`job.ocsc.go.th`, Thailand): **its `robots.txt` writes `Disallow: /` with no `User-agent` line (2026-12-19) — indeterminate, read as the refusal it was written to be; nothing read**

<!-- verified: 2026-12-19 -->

<!-- hosts: job.ocsc.go.th, job3.ocsc.go.th -->
<!-- script: none -->
<!-- countries: TH -->
<!-- terms-read: unreadable · https://job.ocsc.go.th/ · 2026-12-19 -->
<!-- content: indeterminate · **`job.ocsc.go.th/robots.txt`, 2026-12-19 15:40Z: one `Disallow: /` above any group, no `User-agent:` line; `job3.ocsc.go.th` (no `robots.txt`, 404) redirects `/` to `/OCSRegisterWeb/enrollhome`, the exam registration, not a list** · 2026-12-19 -->
<!-- witness: none — nothing read · 2026-12-19 -->
<!-- route: none · `Disallow: /` written with no group: we cannot establish it is aimed at us, and we do not read it as permission; an indeterminate is not probed · 2026-12-19 -->

**What it is.** The OCSC (ก.พ.) runs the civil service's job portal. The press names `job.ocsc.go.th` as the backup site and app «JOB OCSC», and `job3.ocsc.go.th` as the registration for the 2569 general ability exam (ภาค ก.). Both addresses come from the press, not composed.

## What was read, 2026-12-19

`code-europe`, the declared client, `hote-libre` first:
- **`job.ocsc.go.th/robots.txt`** (15:40Z). The file holds one `Disallow: /` and no `User-agent:` line at all. That directive belongs to no group (RFC 9309 §2.2.1), and `_robots` answers `INDETERMINATE`. We honour the intention of a `Disallow`: the operator wrote a refusal of every path, so nothing more was read from this host. This is the reverse of a former defect of ours (#180, `ihararejobs.com`, 2026-09-07): seven `Disallow` lines with no `User-agent` line were read as `allowed` on all seven, because the guard invented a `*` group. A groupless refusal was then opened by our own reading; here it is kept as written.
- **`job3.ocsc.go.th/robots.txt`**: 404, a certain absence of rules. `/` (15:40:29Z, 271 B) is a refresh to `/OCSRegisterWeb/enrollhome`, the exam enrolment, with a commented «ยังไม่เปิดให้บริการ» (not yet open). It is no vacancy list, so it was not followed.

**What would lift it:** a `robots.txt` on `job.ocsc.go.th` whose groups open the job pages. Then the terms, then the list. (Pilote, 2026-12-19: no ruling from the owner is needed; the intention of the `Disallow` decides.)

**Also in Thailand:** the Department of Employment's `smartjob-th.md`.

**Found by the coverage order** of the 3-adapter countries (pilote, 19.12), by a search in Thai.
