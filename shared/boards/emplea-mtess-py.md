# Board measurement — Emplea PY / Bolsa de Empleo (`emplea.mtess.gov.py`, `bolsa.mtess.gov.py`, Paraguay): the Ministry of Labour's job portal — **the vacancy list is behind a login (cédula and password): no route**

<!-- verified: 2026-12-20 -->

<!-- hosts: emplea.mtess.gov.py, bolsa.mtess.gov.py -->
<!-- script: none -->
<!-- route: none · login required: the vacancy list asks for the cédula number and a password, and we never sign in · 2026-12-20 -->
<!-- countries: PY -->
<!-- terms-read: none-found · https://emplea.mtess.gov.py/ · 2026-12-20 -->
<!-- content: indeterminate · **2026-12-20: `bolsa.mtess.gov.py/` (14:26:44Z) and its list link `vacancia_list.php?page=list` (14:26:59Z) were both redirected to `login.php`**, which asks for the cédula number and a password; `bolsa.mtess.gov.py/robots.txt` 404 (no rules), `emplea.mtess.gov.py/robots.txt` refuses `/wp-admin/` only — no vacancy read · 2026-12-20 -->
<!-- witness: none — no list was read · 2026-12-20 -->

**What it is:** the public employment service of the Ministerio de Trabajo, Empleo y Seguridad Social (MTESS). Its
front, «Emplea PY» (`emplea.mtess.gov.py`, WordPress), presents itself as «El mayor portal de oportunidades del país»
and links «Empleos y talentos» to the job board, `bolsa.mtess.gov.py`. A search named it on 2026-12-20. Issue #2597.

**The old portal is gone:** #415 (2026-09-13) found ParaEmpleo (`paraempleo.mtess.gov.py`) answering NXDOMAIN on two
public resolvers. This is its successor.

## What was read (2026-12-20, `bin/fetch-body.py`, `hote-libre.py` first)

| Address | Answer | Time |
|---|---|---|
| `emplea.mtess.gov.py/robots.txt` | 200 — `*` refuses `/wp-admin/` only | 14:26:20Z |
| `emplea.mtess.gov.py/` | 200, 126 693 B — no terms linked; «Empleos y talentos» → `bolsa.mtess.gov.py` | 14:26:23Z |
| `bolsa.mtess.gov.py/robots.txt` | 404 — certainly no rules | 14:26:42Z |
| `bolsa.mtess.gov.py/` | redirected to `login.php` (23 349 B) — no terms linked | 14:26:44Z |
| `bolsa.mtess.gov.py/vacancia_list.php?page=list` (linked by the login page) | redirected to `login.php?return=true` | 14:26:59Z |

The login page asks «INGRESÁ CON TU N° CÉDULA DE IDENTIDAD» with a password (by default the birth date), or the state's
electronic identity (MITIC). **We never sign in**, so no route reaches the vacancies. This is a measurement, not a
declaration that the host is closed.

**What would change this:** a vacancy list served without a login. Measure again then.

## Terms of use

*Read 2026-12-20 for #2273.* Neither `/` (Emplea PY) nor the board's login page links any terms, conditions or legal notice. The result is `none-found`.
