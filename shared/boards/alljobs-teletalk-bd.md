# Board measurement — Alljobs by Teletalk (`alljobs.teletalk.com.bd`, Bangladesh): the state telecom operator's portal for government recruitment, whose job list stays empty to an anonymous visitor and whose API refuses a request without a user's token

<!-- verified: 2026-12-19 -->

<!-- hosts: alljobs.teletalk.com.bd -->
<!-- script: none -->
<!-- countries: BD -->
<!-- terms-read: personal-use · https://alljobs.teletalk.com.bd/terms-and-conditions · 2026-12-19 -->
<!-- content: indeterminate · `robots.txt` (14:42:37Z) answers the app's own HTML, so there are no rules and `certain: False` (#283). The app's bundle `/assets/index-6be20e0a.js` names the API `https://alljobs.teletalk.com.bd/api/v1/govt-jobs`, and its module `govt-jobs-72007621.js` sends every call with `Authorization: Bearer <the user's token>`. **`GET /api/v1/govt-jobs?page=1&limit=20&status=5` without a token: HTTP 400, 169 B** (14:44:13Z). **One tab on `/jobs/government`** (14:44Z, no challenge shown, nothing clicked): a spinner, then the page's frame with **no job**. The list is behind «Sign In/Sign Up», which is never crossed · 2026-12-19 -->
<!-- witness: none — nothing was listed · 2026-12-19 -->

**Found by the pilote's coverage of countries with three adapters** (2026-12-19). Teletalk
Bangladesh, the state-owned operator, runs the application portals of most government
recruitment (`<agency>.teletalk.com.bd`). Alljobs is its job portal for government and private
posts. Government notices themselves are already read from `bdgovtjob.md`.

**Why no adapter:** the list is not shown without an account. The API answers 400 to a request
that carries no user token, and a tab shows an empty page. No login is ever made, and no token
is reproduced. **What would change this:** the list shown to an anonymous visitor. Measure
again then.

## Terms of use

*Read 2026-12-19 for #2273,* in the app's own chunk `/assets/index-6923886b.js` (the page
`/terms-and-conditions`). Clause 6.2: «Users may not use, reproduce, or distribute any content
from the Website without prior written consent». No clause names automated access. The result
is `personal-use`, by the precedent of `kalibrr.md` and `bakeca.md`.
