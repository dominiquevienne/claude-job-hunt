# Board measurement — SINE Minas Gerais (Sedese, `www.mg.gov.br`): the state sends its vacancies to Emprega Brasil (#1833, indeterminate); its own «Painel de Vagas» is a Power BI embed, not used

<!-- verified: 2026-12-09 -->

<!-- hosts: www.mg.gov.br, social.mg.gov.br, dados.mg.gov.br -->
<!-- script: none -->
<!-- countries: BR -->
<!-- terms-read: none-found · https://www.mg.gov.br/ · 2026-12-13 -->
<!-- content: measured · `www.mg.gov.br/servico/encontrar-uma-vaga-de-emprego-modalidade-virtual` (03:24:13Z) gives two routes: «Acessar o site Emprega Brasil» (`empregabrasil.mte.gov.br` — `sine-emprega-brasil.md`, #1833: **indeterminate**, behind the gov.br login and a TLS cipher our client refuses) and «Painel de Vagas do SINE», an `app.powerbi.com/view?r=…` embed. `social.mg.gov.br/` 403 to our client (03:24:01Z, 199 B, not kept). `dados.mg.gov.br`: `/api/` refused to everyone by its rules (03:24:24Z); its HTML search finds no dataset for «sine» (03:24:42Z) · 2026-12-09 -->
<!-- witness: none read · 2026-12-09 -->
<!-- route: none · the state's own list is a Power BI report: its data is queried only with the `X-PowerBI-ResourceKey` the embed carries in its own link — the page's own key, the owner's class; nothing was sent · 2026-12-09 -->

**Not read, by any route.** The state service page sends the job seeker to Emprega Brasil
for the vacancies themselves: «o aplicativo apresentará ao trabalhador apenas as
vagas compatíveis com seu perfil». Those are behind the worker's gov.br account, and Emprega Brasil is itself **indeterminate**
(#1833: TLS handshake refused by our client, vacancies in the gov.br account). Nothing of
Minas Gerais's state SINE is read today.

**The «Painel de Vagas do SINE»** (filter by municipality and occupation) is a Power BI public
report. Reading it would mean sending the resource key the embed holds, which is the owner's
decision (same class as #1797, #1808, #1845's GO BH). It is not used.

**Belo Horizonte's municipal SINE** publishes its own daily sheet: `sine-bh.md`.

## What the terms of use say

Read on 2026-12-13: the links of the page were searched for terms, conditions and legal notices.

No terms of use are linked from its home page (it links a privacy policy only). Nothing was found to quote; this is not a permission.
