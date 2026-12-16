# Board adapter — CVVP (`cvvp.nva.gov.lv`, Latvia): the State Employment Agency's CV and vacancy portal — shipped as `cvvp.py`, the data view its own grid asks, **3 242 vacancies walked to the end**; no street, no farm, no vacancy page

<!-- verified: 2026-12-08 -->

<!-- hosts: cvvp.nva.gov.lv -->
<!-- script: cvvp.py -->
<!-- countries: LV -->
<!-- terms-read: no-clause · https://cvvp.nva.gov.lv/pielikumi/CVVP_lietosanas_noteikumi.pdf · 2026-12-16 -->
<!-- content: measured · **`cvvp.py list` walked `/data/pub_vakance_list` 100 at a time on 2026-12-08 16:35–16:36 UTC: 33 pages, 3 242 distinct vacancies**, title, employer, posted, until, pay and place on all 3 242; Rīga 1 421, Daugavpils 128, Liepāja 108 · 2026-12-08 -->
<!-- witness: none — the view returns no total and the grid states none · 2026-12-08 -->

**The first of Latvia's order of market (the pilot's queue of 2026-12-08: the
countries with a single adapter — CV.lv — public service first), measured
2026-12-08 16:30–16:36 UTC; issue #1792.** The data's address was read in the bundle
and confronted with the rules **before** any tab; no tab was opened.

```
rules        /robots.txt                            200, 2 676 B — `*` Allow /; ClaudeBot and ~25 named crawlers
                                                    refused, Claude-User not named → read under `*` (07.09);
                                                    Content-Signal: search=yes, ai-train=no, use=reference
the portal   /                                      200, 2 152 B — an AngularJS shell (`burvisApp`)
the bundle   /js/app.c3ad5b62.js                    PubVakListCtrl → view `pub_vakance_list`, asked as
                                                    ./data/<view>?offset=O&limit=L
the view     /data/pub_vakance_list?offset=0&limit=5     200, a JSON list, no total
             …&limit=500                            400 — refused; 100 is served
the adapter  cvvp.py list                           33 × 100, 3 242 vacancies, 16:35–16:36 UTC
```

## The place

`vieta` is the workplace address: «Raiņa iela 3, Sigulda, Siguldas nov.», and in the
country the property's name first («Rūja, Jeri, Jeru pag., Valmieras nov.»). A farm
or a building cannot be told from a village, so the place starts at the parish
(`pag.`), else at the town just before the municipality (`nov.`), else it is the last
part alone, and it ends at the municipality. On the run: 0 places with a digit, 0 with
more than two parts.

## What the terms of use say

Read on 2026-12-16 at the address in this card's header: the two-page PDF «Portāla lietošanas noteikumi», which the
portal's footer links once its script has built the page (seen in a browser tab), fetched by `bin/fetch-body.py` as
Claude-User. The attempt of 2026-12-11 had answered 404. No sentence names robots, crawlers, automated access or a
limit to personal use. The one clause on reuse asks for the source to be named:

> «citējot vai atsaucoties uz Portālā iegūto informāciju, norādīt informācijas avotu – pārpublicēšanas gadījumā atsauce uz autortiesību īpašnieku ir obligāta.»

In English: when quoting or referring to information obtained on the portal, name the source; on republication a
reference to the copyright holder is compulsory. Clause 4.5 forbids unauthorised actions against the portal's speed
and security. **The reading applied:** the adapter reads 100 vacancies per request and keeps each advert's own
address, which names the source.
