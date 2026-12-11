"""`jobbank_dk.py`: Akademikernes Jobbank and SOSU.nu (#2184, #2185). No test here reaches the network.

The cards, counts and pagers are copied VERBATIM from the pages served on 2026-12-10 between 13:14Z and 13:16Z; only the
summary (never read), the star button, the `noscript` copy of the logo and the 1-pixel `data:` images are cut, and runs of
blanks reduced. No fixture carries a person's name, telephone or e-mail; the titles with a contact are synthetic."""
import _offline  # noqa: F401 — first: no test leaves the machine

import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import sys
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "job-scan", "scripts")
sys.path.insert(0, SCRIPTS)

TODAY = datetime.date(2026, 12, 10)
J, S = "https://jobbank.dk", "https://sosu.nu"

PLAIN = r"""<div class="job-item-container job-level-2">
 <div class="job-actions"></div>
 <div name="3172157" class="job-item" id="jobItem3172157" target="_self"> 
 <div class="clickable job-image" style="background: url('/media-data/company-branding/31848.jpg?413f2b41b4c892cb370e3923e20ba3af') top center; background-size: cover;" onclick="document.location.href='/job/3172157/kerteminde-kommune/miljosagsbehandler-indenfor-jordomradet/'">
 <div class="job-logo-square" >
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/31848/?s=s" src="" style="display: block;" alt="Kerteminde Kommune - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3172157/kerteminde-kommune/miljosagsbehandler-indenfor-jordomradet/">
 <div class="job-header"> 
 Miljøsagsbehandler indenfor jordområdet
 </div>
 <div class="job-teaser">
 Fuldtidsjob hos Kerteminde Kommune, Fyn
 <span class="spacer-left">(
 <i class="fa fa-laptop spacer-right"></i>Delvist fjernarbejde
 )</span>
 </div>
 <div class="job-description"> (the summary, cut) </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 03.12.2026
 </span>
 <span class="job-date-application">
 <i class="mdi mdi-bell spacer-right"></i>Frist: 31.12.2026
 </span>
 <span>
 <a href="/virksomheder/31848/info/kerteminde-kommune"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
PHD = r"""<div class="job-item-container job-level-1">
 <div class="job-actions"></div>
 <div name="3176617" class="job-item" id="jobItem3176617" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/3176617/cern-the-european-research-center-of-particle-physics/doctoral-student-programme-2027-2/'">
 <div class="job-logo-square" >
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/33134/?s=s" src="" style="display: block;" alt="CERN - The European Research Center of Particle Physics - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3176617/cern-the-european-research-center-of-particle-physics/doctoral-student-programme-2027-2/">
 <div class="job-header"> 
 Doctoral Student Programme 2027-2
 </div>
 <div class="job-teaser">
 Fuldtidsjob, Ph.d. & Postdoc hos CERN - The European Research Center of Particle Physics, Udlandet (øvrige)
 </div>
 <div class="job-description"> (the summary, cut) </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 09.12.2026
 </span>
 <span class="job-date-application">
 <i class="mdi mdi-bell spacer-right"></i>Frist: 03.03.2027
 </span>
 <span>
 <a href="/virksomheder/33134/profil/cern-the-european-research-center-of-particle-physics"><i class="mdi mdi-briefcase spacer-right"></i>Virksomhedsprofil</a>
 </span>
 <span>
 <a href="/virksomheder/33134/info/cern-the-european-research-center-of-particle-physics"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
OLD = r"""<div class="job-item-container job-level-1">
 <div class="job-actions"></div>
 <div name="3012052" class="job-item" id="jobItem3012052" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/3012052/cern-the-european-research-center-of-particle-physics/theoretical-physicist-th-sp-2026-68-ld/'">
 <div class="job-logo-square" >
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/33134/?s=s" src="" style="display: block;" alt="CERN - The European Research Center of Particle Physics - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3012052/cern-the-european-research-center-of-particle-physics/theoretical-physicist-th-sp-2026-68-ld/">
 <div class="job-header"> 
 Theoretical Physicist (TH-SP-2026-68-LD)
 </div>
 <div class="job-teaser">
 Ph.d. & Postdoc hos CERN - The European Research Center of Particle Physics, Udlandet (øvrige)
 </div>
 <div class="job-description"> (the summary, cut) </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 06.07.2026
 </span>
 <span class="job-date-application">
 <i class="mdi mdi-bell spacer-right"></i>Frist: snarest muligt 
 </span>
 <span>
 <a href="/virksomheder/33134/profil/cern-the-european-research-center-of-particle-physics"><i class="mdi mdi-briefcase spacer-right"></i>Virksomhedsprofil</a>
 </span>
 <span>
 <a href="/virksomheder/33134/info/cern-the-european-research-center-of-particle-physics"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
EVENT = r"""<div class="job-item-container job-level-0">
 <div class="job-actions"></div>
 <div name="3175359" class="job-item" id="jobItem3175359" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/3175359/konsulenhuset-ballisager-as/event-og-kursuskoordinator-til-prosa/'">
 <div class="job-logo-small">
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/66388/?s=s" src="" style="display: block;" alt="Konsulenhuset ballisager A/S - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3175359/konsulenhuset-ballisager-as/event-og-kursuskoordinator-til-prosa/">
 <div class="job-header"> 
 <i class="mdi mdi-calendar-text spacer-right" title="Event"></i> Event- og kursuskoordinator til PROSA
 </div>
 <div class="job-teaser">
 Event via Konsulenhuset ballisager A/S, Storkøbenhavn
 </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 07.12.2026
 </span>
 <span class="job-date-application">
 Eventdato: løbende
 </span>
 <span class="job-recruiter" title="Opslaget er publiceret via en rekrutteringvirksomhed og jobbet er derfor ikke nødvendigvis i selve i virksomheden."><i class="mdi mdi-handshake spacer-right"></i> Rekrutteringsfirma</span>
 <span class="job-ai" title="Jobbet involverer arbejde med AI & NewTech"><i class="mdi mdi-head-cog spacer-right" style="font-size: 120%;"></i>NewTech & AI</span>
 <span>
 <a href="/virksomheder/66388/info/konsulenhuset-ballisager-as"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
STUDY = r"""<div class="job-item-container job-level-0">
 <div class="job-actions"></div>
 <div name="2750724" class="job-item" id="jobItem2750724" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/2750724/aibel-as/write-your-bachelors-thesis-with-aibel/'">
 <div class="job-logo-small">
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/54251/?s=s" src="" style="display: block;" alt="Aibel AS - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/2750724/aibel-as/write-your-bachelors-thesis-with-aibel/">
 <div class="job-header"> 
 Write Your Bachelor's Thesis with Aibel
 </div>
 <div class="job-teaser">
 Studieprojekt/speciale hos Aibel AS, Udlandet (Norge)
 </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 27.10.2026
 </span>
 <span class="job-date-application">
 <i class="mdi mdi-bell spacer-right"></i>Frist: 31.12.2026
 </span>
 <span>
 <a href="/virksomheder/54251/info/aibel-as"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
PLACEMENT = r"""<div class="job-item-container job-level-1">
 <div class="job-actions"></div>
 <div name="3174218" class="job-item" id="jobItem3174218" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/3174218/klima-energi-og-forsyningsministeriet/praktikant-til-arbejdet-med-danmarks-internationale-klimadiplomati/'">
 <div class="job-logo-square" >
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/46643/?s=s" src="" style="display: block;" alt="Klima-, Energi- og Forsyningsministeriet - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3174218/klima-energi-og-forsyningsministeriet/praktikant-til-arbejdet-med-danmarks-internationale-klimadiplomati/">
 <div class="job-header"> 
 Praktikant til arbejdet med Danmarks internationale klimadiplomati
 </div>
 <div class="job-teaser">
 Praktikplads hos Klima-, Energi- og Forsyningsministeriet, Storkøbenhavn, Øresundsregionen
 </div>
 <div class="job-description"> (the summary, cut) </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 07.12.2026
 </span>
 <span class="job-date-application">
 <i class="mdi mdi-bell spacer-right"></i>Frist: 21.12.2026
 </span>
 <span>
 <a href="/virksomheder/46643/info/klima-energi-og-forsyningsministeriet"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
MIXED = r"""<div class="job-item-container job-level-1">
 <div class="job-actions"></div>
 <div name="3171317" class="job-item" id="jobItem3171317" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/3171317/region-syddanmark/kirurgisk-fysioterapeut-soges-til-fast-stilling-pa-kolding-sygehus/'">
 <div class="job-logo-square" >
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/28105/?s=s" src="" style="display: block;" alt="Region Syddanmark - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3171317/region-syddanmark/kirurgisk-fysioterapeut-soges-til-fast-stilling-pa-kolding-sygehus/">
 <div class="job-header"> 
 Kirurgisk fysioterapeut søges til fast stilling på Kolding Sygehus
 </div>
 <div class="job-teaser">
 Fuldtidsjob, Praktikplads hos Region Syddanmark, Sydøstjylland
 </div>
 <div class="job-description"> (the summary, cut) </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 02.12.2026
 </span>
 <span class="job-date-application">
 <i class="mdi mdi-bell spacer-right"></i>Frist: 16.12.2026
 </span>
 <span>
 <a href="/virksomheder/28105/profil/region-syddanmark"><i class="mdi mdi-briefcase spacer-right"></i>Virksomhedsprofil</a>
 </span>
 <span>
 <a href="/virksomheder/28105/info/region-syddanmark"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
MORE = r"""<div class="job-item-container job-level-0">
 <div class="job-actions"></div>
 <div name="3091443" class="job-item" id="jobItem3091443" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/3091443/as3-btb-as/kliniske-psykologer-med-egen-klinik/'">
 <div class="job-logo-small">
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/25596/?s=s" src="" style="display: block;" alt="AS3 BtB A/S - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3091443/as3-btb-as/kliniske-psykologer-med-egen-klinik/">
 <div class="job-header"> 
 Kliniske psykologer med egen klinik
 </div>
 <div class="job-teaser">
 Freelance hos AS3 BtB A/S, Storkøbenhavn, Sydsjælland & Øer, Fyn +5 andre
 </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 25.11.2026
 </span>
 <span class="job-date-application">
 <i class="mdi mdi-bell spacer-right"></i>Frist: snarest muligt 
 </span>
 <span>
 <a href="/virksomheder/25596/info/as3-btb-as"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
IN_DAYS = r"""<div class="job-item-container job-level-1">
 <div class="job-actions"></div>
 <div name="3174573" class="job-item" id="jobItem3174573" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/3174573/cern-the-european-research-center-of-particle-physics/mechanical-technician-te-vsc-scc-2026-212-grae/'">
 <div class="job-logo-square" >
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/33134/?s=s" src="" style="display: block;" alt="CERN - The European Research Center of Particle Physics - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3174573/cern-the-european-research-center-of-particle-physics/mechanical-technician-te-vsc-scc-2026-212-grae/">
 <div class="job-header"> 
 <i class="mdi mdi-bell-ring text-red spacer-right" title="Bemærk: Ansøgningsfrist om 3 dage!"></i>
 Mechanical Technician (TE-VSC-SCC-2026-212-GRAE)
 </div>
 <div class="job-teaser">
 Fuldtidsjob, Graduate/trainee hos CERN - The European Research Center of Particle Physics, Udlandet (øvrige)
 </div>
 <div class="job-description"> (the summary, cut) </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 07.12.2026
 </span>
 <span class="job-date-application">
 <span class="text-red"><i class="mdi mdi-bell-ring spacer-right"></i>Frist om 3 dage!</span>
 </span>
 <span>
 <a href="/virksomheder/33134/profil/cern-the-european-research-center-of-particle-physics"><i class="mdi mdi-briefcase spacer-right"></i>Virksomhedsprofil</a>
 </span>
 <span>
 <a href="/virksomheder/33134/info/cern-the-european-research-center-of-particle-physics"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
LAST_DAY = r"""<div class="job-item-container job-level-1">
 <div class="job-actions"></div>
 <div name="3167696" class="job-item" id="jobItem3167696" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/3167696/region-syddanmark/fysioterapeut-til-tvaerfagligt-smertecenter-pa-middelfart-naerhospital-slb/'">
 <div class="job-logo-square" >
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/28105/?s=s" src="" style="display: block;" alt="Region Syddanmark - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/3167696/region-syddanmark/fysioterapeut-til-tvaerfagligt-smertecenter-pa-middelfart-naerhospital-slb/">
 <div class="job-header"> 
 <i class="mdi mdi-bell-ring text-red spacer-right" title="Bemærk: Ansøgningsfrist om 0 dage!"></i>
 Fysioterapeut til Tværfagligt Smertecenter på Middelfart Nærhospital, SLB
 </div>
 <div class="job-teaser">
 Fuldtidsjob, Vikariat hos Region Syddanmark, Sydøstjylland
 </div>
 <div class="job-description"> (the summary, cut) </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 26.11.2026
 </span>
 <span class="job-date-application">
 <span class="text-red"><i class="mdi mdi-bell-ring spacer-right"></i>Frist i dag! </span> 
 </span>
 <span>
 <a href="/virksomheder/28105/profil/region-syddanmark"><i class="mdi mdi-briefcase spacer-right"></i>Virksomhedsprofil</a>
 </span>
 <span>
 <a href="/virksomheder/28105/info/region-syddanmark"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
UNPAID = r"""<div class="job-item-container job-level-0">
 <div class="job-actions"></div>
 <div name="1541071" class="job-item" id="jobItem1541071" target="_self"> 
 <div class="clickable job-image" onclick="document.location.href='/job/1541071/finans-danmark/bliv-frivillig-gaeldsradgiver/'">
 <div class="job-logo-small">
 <img border="0" class="lazy" data-original="/images/dynamic/company/logo/16278/?s=s" src="" style="display: block;" alt="Finans Danmark - logo" />
 </div>
 </div>
 <div class="job-content">
 <a href="/job/1541071/finans-danmark/bliv-frivillig-gaeldsradgiver/">
 <div class="job-header"> 
 Bliv frivillig gældsrådgiver
 </div>
 <div class="job-teaser">
 Fuldtidsjob hos Finans Danmark, Storkøbenhavn, Sydsjælland & Øer, Fyn +4 andre (ulønnet)
 </div>
 </a>
 <div class="info-links">
 <span class="job-date-updated">
 <i class="mdi mdi-calendar-blank spacer-right"></i>Opdateret: 30.10.2026
 </span>
 <span class="job-date-application">
 <i class="mdi mdi-bell spacer-right"></i>Frist: snarest muligt 
 </span>
 <span>
 <a href="/virksomheder/16278/info/finans-danmark"><i class="mdi mdi-chart-bar spacer-right"></i>Talentefterspørgsel</a>
 </span>
 </div>
 </div> </div>
</div>"""
S_ASAP = r"""<a class="job-item-container job-item-level-3 mb-5 company28105 " id="job-item-2415341" href="/job/2415341/region-syddanmark/er-du-tidligerepensioneret-sygeplejerske-sosu-eller-anden-sundhedsfaglig-medarbejder/" data-jobid="2415341">
 <i class="mdi mdi-checkbox-marked-circle-outline icon-visited" title=""></i>
 <img data-src="/media-data/company-branding/28105.jpg" src="" class="job-item-branding lazyload" />
 <div class="p-3 job-item job-item-level-3">
 <div class="job-item-text">
 <h3 class="job-item-header">Er du tidligere/pensioneret sygeplejerske, SOSU eller anden sundhedsfaglig medarbejder?</h3>
 <h4 class="job-item-info">
 <i class="mdi mdi-hospital-box mdi-24px mr-1 align-middle" title="Jobbet er i en sundshedsvirksomhed/region"></i> Region Syddanmark
 </h4>
 <div class="job-item-resume"> (the summary, cut) </div>
 <div class="job-item-categories">
 <i class="mdi mdi-map-marker mr-1"></i> 
 Sydøstjylland </div>
 <div class="job-item-footer">
 <i class="mdi mdi-calendar mr-1"></i> 
 Opdateret d. 27.10.2026,
 ansøgningsfrist: hurtigst muligt
 </div>
 </div>
 <div class="job-item-logo">
 <img class="lazyload" data-src="/images/dynamic/company/logo/28105/?s=s" src="" alt="Region Syddanmark - logo" width="150" height="150" />
 </div>
 </div>
</a>"""
S_DATED = r"""<a class="job-item-container job-item-level-2 mb-5 company19159 " id="job-item-3168453" href="/job/3168453/kobenhavns-kommune/social-og-sundhedsassistenter-soges-til-kobenhavns-kommune-find-dit-match-pa-botilbud-for-voksne-i-socialforvaltningen/" data-jobid="3168453">
 <i class="mdi mdi-checkbox-marked-circle-outline icon-visited" title=""></i>
 <div class="p-3 job-item job-item-level-2">
 <div class="job-item-text">
 <h3 class="job-item-header">Social- og sundhedsassistenter søges til Københavns Kommune – find dit match på botilbud for voksne i Socialforvaltningen</h3>
 <h4 class="job-item-info">
 <i class="mdi mdi-shield-outline mdi-24px mr-1 align-middle" title="Jobbet er på en kommunal arbejdsplads"></i> Københavns Kommune
 </h4>
 <div class="job-item-resume"> (the summary, cut) </div>
 <div class="job-item-categories">
 <i class="mdi mdi-map-marker mr-1"></i> 
 Storkøbenhavn, Øresundsregionen </div>
 <div class="job-item-footer">
 <i class="mdi mdi-calendar mr-1"></i> 
 Opdateret d. 27.11.2026,
 <b class="text-danger">
 <i class="fa fa-bell mx-1"></i>
 ansøgningsfrist d. 13.12.2026
 </b>
 </div>
 </div>
 <div class="job-item-logo">
 <img class="lazyload" data-src="/images/dynamic/company/logo/19159/?s=s" src="" alt="Københavns Kommune - logo" width="150" height="150" />
 </div>
 </div>
</a>"""
S_AGENCY = r"""<a class="job-item-container job-item-level-2 mb-5 company121102 " id="job-item-3167658" href="/job/3167658/kvik-vikar/ssaer-ssher-og-ufaglaerte-soges-til-privat-hjemmepleje-i-greve/" data-jobid="3167658">
 <i class="mdi mdi-checkbox-marked-circle-outline icon-visited" title=""></i>
 <div class="p-3 job-item job-item-level-2">
 <div class="job-item-text">
 <h3 class="job-item-header">SSA'er, SSH'er og ufaglærte søges til privat hjemmepleje i Greve</h3>
 <h4 class="job-item-info">
 <i class="mdi mdi-account-group mdi-24px mr-1 align-middle" title="Jobbet er publiceret via en vikarbureau / rekrutteringsvirksomhed"></i> Kvik Vikar
 </h4>
 <div class="job-item-resume"> (the summary, cut) </div>
 <div class="job-item-categories">
 <i class="mdi mdi-map-marker mr-1"></i> 
 Storkøbenhavn, Øresundsregionen </div>
 <div class="job-item-footer">
 <i class="mdi mdi-calendar mr-1"></i> 
 Opdateret d. 26.11.2026,
 ansøgningsfrist: hurtigst muligt
 </div>
 </div>
 <div class="job-item-logo">
 <img class="lazyload" data-src="/images/dynamic/company/logo/121102/?s=s" src="" alt="Kvik Vikar - logo" width="150" height="150" />
 </div>
 </div>
</a>"""
S_TRAINEE = r"""<a class="job-item-container job-item-level-0 mb-5 company31792 " id="job-item-3173900" href="/job/3173900/halsnaes-kommune/bliv-social-og-sundhedshjaelperelev-i-halsnaes-kommune-2027-fa-stotte-hele-vejen-og-jobgaranti-efter-uddannelsen/" data-jobid="3173900">
 <i class="mdi mdi-checkbox-marked-circle-outline icon-visited" title=""></i>
 <div class="p-3 job-item job-item-level-0">
 <div class="job-item-text">
 <h3 class="job-item-header">Bliv social- og sundhedshjælperelev i Halsnæs Kommune 2027 - få støtte hele vejen og jobgaranti efter uddannelsen</h3>
 <h4 class="job-item-info">
 <i class="mdi mdi-shield-outline mdi-24px mr-1 align-middle" title="Jobbet er på en kommunal arbejdsplads"></i> Halsnæs Kommune
 </h4>
 <div class="job-item-resume"> (the summary, cut) </div>
 <div class="job-item-categories">
 <i class="mdi mdi-map-marker mr-1"></i> 
 Nordsjælland </div>
 <div class="job-item-footer">
 <i class="mdi mdi-calendar mr-1"></i> 
 Opdateret d. 07.12.2026,
 ansøgningsfrist d. 07.03.2027
 </div>
 </div>
 <div class="job-item-logo">
 <img class="lazyload" data-src="/images/dynamic/company/logo/31792/?s=s" src="" alt="Halsnæs Kommune - logo" width="150" height="150" />
 </div>
 </div>
</a>"""
J_HEAD = r"""<h1 class="page-title">
					11.351 
											job og karriereopslag i dag
									</h1>"""
J_PAGER = r"""<a href="https://jobbank.dk/job?&page=1">1</a>
<a href="https://jobbank.dk/job?&page=2">2</a>
<a href="https://jobbank.dk/job?&page=3">3</a>"""
S_HEAD = r"""<span id="jobTotal">1950</span>"""
S_PAGER = r"""<a href="/job/?page=2">2
<a href="/job/?page=3">3
<a href="/job/?page=4">4"""
S_MAP = r"""<urlset xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xsi:schemaLocation="http://www.sitemaps.org/schemas/sitemap/0.9 http://www.sitemaps.org/schemas/sitemap/0.9/sitemap.xsd" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
	<url><loc>https://sosu.nu/job/2415341/</loc><changefreq>daily</changefreq><lastmod>2026-10-27</lastmod></url></urlset>"""

def load():
    spec = importlib.util.spec_from_file_location("_t_jobbank_dk", os.path.join(SCRIPTS, "jobbank_dk.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sitemap(host, *ids):
    """The served sitemap's own shape (S_MAP), with these numbers."""
    head, unit = S_MAP.split("<url>")[0], "<url>" + S_MAP.split("<url>")[1].split("</url>")[0] + "</url>"
    return head + "".join(unit.replace("https://sosu.nu/job/2415341/", f"{host}/job/{i}/") for i in ids) + "</urlset>"


def jpage(*cards, stated="11.351", last=1):
    return (J_HEAD.replace("11.351", stated) + "".join(cards)
            + "".join(f'<a href="https://jobbank.dk/job?&page={n}">{n}</a>' for n in range(1, last + 1)))


def spage(*cards, stated="1950", last=1):
    return S_HEAD.replace("1950", stated) + "".join(cards) + "".join(f'<a href="/job/?page={n}">{n}</a>' for n in range(2, last + 1))


def run(board, served, today=TODAY, **opts):
    """(records, stderr, exit code, addresses asked). `served` maps an address to a body, a code, or a list of them."""
    mod, asked = load(), []
    mod.gate = lambda url: None

    def get(url):
        asked.append(url)
        v = served.get(url, 404)
        if isinstance(v, list):
            v = v.pop(0) if len(v) > 1 else v[0]
        return (v, "") if isinstance(v, int) else (200, v)
    a = argparse.Namespace(**dict({"board": board, "pages": None, "limit": None, "max_age": 60, "with_trainees": False}, **opts))
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            mod.cmd_list(a, get=get, today=today)
        except SystemExit as e:
            code = e.code or 0
    return [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), code, asked


def jobbank(*cards, theirs=("1",), own=(), **opts):
    """One page of jobbank.dk, with both sitemaps."""
    return run("jobbank", {J + "/job/": jpage(*cards), S + "/sitemap/xml/jobs/": sitemap(S, *theirs),
                           J + "/sitemap/xml/jobs/": sitemap(J, *(own or ("3172157",)))}, **opts)


def sosu(*cards, trainees=(S_TRAINEE,), theirs=("1",), **opts):
    return run("sosu", {S + "/job/": spage(*cards), S + "/job/?kategori=2": spage(*trainees, stated="132"),
                        J + "/sitemap/xml/jobs/": sitemap(J, *theirs), S + "/sitemap/xml/jobs/": sitemap(S, "2415341")}, **opts)


class TheCardReadsExactly(unittest.TestCase):
    def test_a_jobbank_card(self):
        recs, err, code, _ = jobbank(PLAIN)
        self.assertEqual(code, 0, err)
        self.assertEqual(recs, [{
            "source": "jobbank_dk", "country": "DK", "ledger_id": "jobbank_dk:3172157", "id": "3172157",
            "url": "https://jobbank.dk/job/3172157/kerteminde-kommune/miljosagsbehandler-indenfor-jordomradet/",
            "title": "Miljøsagsbehandler indenfor jordområdet", "employer": "Kerteminde Kommune", "through_agency": False,
            "places": ["Fyn"], "places_more": 0, "types": ["Fuldtidsjob"], "unpaid": False, "phd": False, "trainee": False,
            "remote": "Delvist fjernarbejde", "updated": "2026-12-03", "closes": "2026-12-31", "same_as": None,
            "withheld_fields": None, "contacts_withheld": None}])
        self.assertEqual(tuple(recs[0]), load().KEEP)

    def test_a_sosu_card(self):
        recs, err, code, _ = sosu(S_DATED)
        self.assertEqual(code, 0, err)
        self.assertEqual({k: recs[0][k] for k in ("source", "country", "ledger_id", "title", "employer", "through_agency", "places", "types",
                                                  "phd", "updated", "closes")},
                         {"source": "sosu_nu", "country": "DK", "ledger_id": "sosu_nu:3168453",
                          "title": "Social- og sundhedsassistenter søges til Københavns Kommune – find dit match på botilbud for voksne i Socialforvaltningen",
                          "employer": "Københavns Kommune", "through_agency": False, "places": ["Storkøbenhavn", "Øresundsregionen"],
                          "types": None, "phd": None, "updated": "2026-11-27", "closes": "2026-12-13"})
        self.assertTrue(recs[0]["url"].startswith("https://sosu.nu/job/3168453/kobenhavns-kommune/"))

    def test_an_agency_is_said_on_both_boards(self):
        self.assertEqual([(r["employer"], r["through_agency"]) for r in sosu(S_AGENCY)[0]], [("Kvik Vikar", True)])
        self.assertEqual([(r["employer"], r["through_agency"]) for r in jobbank(EVENT)[0]], [("Konsulenhuset ballisager A/S", True)])

    def test_the_summary_is_never_emitted(self):
        for recs in (jobbank(PLAIN)[0], sosu(S_DATED)[0]):
            self.assertNotIn("summary", json.dumps(recs))

    def test_the_employer_reads_without_the_logo_s_name(self):
        for card in (PLAIN, MORE):
            with_logo, without = jobbank(card)[0][0], jobbank(card.replace(" - logo", ""))[0][0]
            self.assertEqual((with_logo["employer"], with_logo["places"]), (without["employer"], without["places"]))


class TheDates(unittest.TestCase):
    def closes(self, card, **k):
        return [(r["closes"], r["updated"]) for r in jobbank(card, **k)[0]]

    def test_the_relative_deadlines_count_from_the_day_of_the_run(self):
        self.assertEqual(self.closes(IN_DAYS), [("2026-12-13", "2026-12-07")])
        self.assertEqual(self.closes(IN_DAYS, today=datetime.date(2026, 12, 31)), [("2027-01-03", "2026-12-07")])
        self.assertEqual(self.closes(IN_DAYS.replace("om 3 dage!</span>", "om 1 dag!</span>")), [("2026-12-11", "2026-12-07")])
        self.assertEqual(self.closes(LAST_DAY), [("2026-12-10", "2026-11-26")])

    def test_as_soon_as_possible_is_no_date_and_falls_under_the_age(self):
        recs, err, code, _ = sosu(S_ASAP)
        self.assertEqual([(r["closes"], r["updated"]) for r in recs], [(None, "2026-10-27")])
        self.assertNotIn("in a form not read", err)
        recs, err, code, _ = jobbank(OLD, PLAIN)         # updated 2026-07-06, «snarest muligt»
        self.assertEqual([r["id"] for r in recs], ["3172157"])
        self.assertIn("1 with no closing date and posted more than 60 days ago", err)
        self.assertEqual(len(jobbank(OLD, max_age=0)[0]), 1)

    def test_past_its_deadline_is_closed_and_counted(self):
        recs, err, code, _ = jobbank(PLAIN, today=datetime.date(2027, 1, 1))
        self.assertEqual((recs, code), ([], 0))
        self.assertIn("1 closed by the advert's own date", err)
        self.assertIn("0 open today among the 1 read", err)
        self.assertEqual(len(jobbank(PLAIN, today=datetime.date(2026, 12, 31))[0]), 1)

    def test_a_deadline_in_another_form_is_emitted_and_counted(self):
        recs, err, _, _ = jobbank(PLAIN.replace("Frist: 31.12.2026", "Frist: ved nytår"))
        self.assertEqual([r["closes"] for r in recs], [None])
        self.assertIn("1 deadline(s) in a form not read", err)
        self.assertNotIn("in a form not read", jobbank(PLAIN)[1])

    def test_no_date_at_all_is_emitted_and_counted(self):
        recs, err, _, _ = jobbank(PLAIN.replace("Frist: 31.12.2026", "Frist: snarest muligt").replace("Opdateret: 03.12.2026", "Opdateret:"))
        self.assertEqual([(r["closes"], r["updated"]) for r in recs], [(None, None)])
        self.assertIn("1 emitted with neither date", err)


class WhatIsSetAsideIsTheSitesOwnCategory(unittest.TestCase):
    def test_the_study_project_the_placement_and_the_job(self):
        recs, err, code, _ = jobbank(STUDY, PLACEMENT, MIXED, PHD, PLAIN)
        self.assertEqual([r["id"] for r in recs], ["3171317", "3176617", "3172157"])
        self.assertIn("2 set aside on the site's own category: 1 career posts (study project, start-up project), 1 trainee places", err)
        self.assertEqual(code, 0)

    def test_a_card_with_a_job_type_beside_the_placement_is_a_job(self):
        self.assertEqual([(r["types"], r["trainee"]) for r in jobbank(MIXED)[0]], [(["Fuldtidsjob", "Praktikplads"], False)])

    def test_a_start_up_project_is_a_career_post(self):
        recs, err, _, _ = jobbank(STUDY.replace("Studieprojekt/speciale hos", "Iværksætterprojekt hos"), PLAIN)
        self.assertEqual(len(recs), 1)
        self.assertIn("1 career posts", err)

    def test_with_trainees_lets_the_placements_through_marked(self):
        recs, err, _, _ = jobbank(STUDY, PLACEMENT, with_trainees=True)
        self.assertEqual([(r["id"], r["trainee"]) for r in recs], [("3174218", True)])
        self.assertIn("1 trainee places read and let through", err)
        recs, _, _, _ = sosu(S_TRAINEE, S_DATED, with_trainees=True)
        self.assertEqual([(r["id"], r["trainee"]) for r in recs], [("3173900", True), ("3168453", False)])

    def test_a_phd_place_is_a_job_flagged_and_counted(self):
        recs, err, _, _ = jobbank(PHD, PLAIN)
        self.assertEqual([r["phd"] for r in recs], [True, False])
        self.assertIn("1 Ph.D. or postdoc places, 0 graduate programmes", err)
        self.assertIn("0 Ph.D. or postdoc places, 1 graduate programmes", jobbank(IN_DAYS)[1])

    def test_a_post_typed_event_is_emitted_and_counted(self):
        recs, err, _, _ = jobbank(EVENT)
        self.assertEqual([(r["types"], r["title"], r["closes"]) for r in recs], [(["Event"], "Event- og kursuskoordinator til PROSA", None)])
        self.assertIn("1 typed only «Event»", err)
        self.assertNotIn("in a form not read", err)

    def test_an_unpaid_post_is_marked_and_its_place_reads(self):
        recs, err, _, _ = jobbank(UNPAID, PLAIN)
        self.assertEqual([(r["unpaid"], r["places"], r["places_more"]) for r in recs],
                         [(True, ["Storkøbenhavn", "Sydsjælland & Øer", "Fyn"], 4), (False, ["Fyn"], 0)])
        self.assertIn("1 marked unpaid", err)

    def test_sosu_s_trainee_places_are_the_ids_of_its_filter(self):
        recs, err, code, asked = sosu(S_TRAINEE, S_DATED)
        self.assertEqual([r["id"] for r in recs], ["3168453"])
        self.assertIn("0 career posts (study project, start-up project), 1 trainee places", err)
        self.assertEqual(asked[0], S + "/job/?kategori=2")

    def test_the_filter_s_second_page_is_read_and_a_missing_one_is_said(self):
        pages = {S + "/job/": spage(S_DATED, S_AGENCY, S_TRAINEE), J + "/sitemap/xml/jobs/": sitemap(J, "1"), S + "/sitemap/xml/jobs/": sitemap(S, "1"),
                 S + "/job/?kategori=2": spage(S_TRAINEE, last=2), S + "/job/?kategori=2&page=2": spage(S_AGENCY)}
        recs, err, code, _ = run("sosu", dict(pages))
        self.assertEqual(([r["id"] for r in recs], code), (["3168453"], 0), err)
        pages[S + "/job/?kategori=2&page=2"] = 500
        recs, err, code, _ = run("sosu", pages)
        self.assertEqual(code, 6)
        self.assertIn("the trainee places of this page are not known", err)


class ThePlacesGiveTheCountry(unittest.TestCase):
    def country(self, *places, more=0):
        return load().country(list(places), more)

    def test_the_country_is_established_or_null(self):
        self.assertEqual(self.country("Fyn"), "DK")
        self.assertEqual(self.country("Storkøbenhavn", "Øresundsregionen"), "DK")
        self.assertEqual(self.country("Udlandet (Sverige)"), "SE")
        self.assertEqual(self.country("Udlandet (Norge)"), "NO")
        for places in (("Udlandet (øvrige)",), ("Grønland & Færøerne",), ("Øresundsregionen",), ("Fyn", "Udlandet (Sverige)"),
                       ("Fyn", "Udlandet (øvrige)"), ("Fyn", "Et nyt sted"), ()):
            self.assertIsNone(self.country(*places), places)
        self.assertIsNone(self.country("Fyn", more=5))

    def test_a_place_abroad_is_emitted_without_a_country_and_counted(self):
        recs, err, _, _ = jobbank(PHD, PLAIN)
        self.assertEqual([(r["country"], r["places"]) for r in recs], [(None, ["Udlandet (øvrige)"]), ("DK", ["Fyn"])])
        self.assertIn("1 with no country established", err)

    def test_a_cut_list_of_places_says_how_many_are_missing(self):
        r = jobbank(MORE)[0][0]
        self.assertEqual((r["employer"], r["places"], r["places_more"], r["country"]),
                         ("AS3 BtB A/S", ["Storkøbenhavn", "Sydsjælland & Øer", "Fyn"], 5, None))


class TheSameAdvertOnBothBoards(unittest.TestCase):
    def test_both_emit_it_and_each_names_the_other(self):
        recs, err, _, asked = jobbank(PLAIN, MIXED, theirs=("3172157", "99"))
        self.assertEqual([r["same_as"] for r in recs], ["sosu_nu:3172157", None])
        self.assertIn("1 also on sosu.nu", err)
        self.assertIn(S + "/sitemap/xml/jobs/", asked)
        recs, err, _, _ = sosu(S_DATED, S_AGENCY, theirs=("3167658",))
        self.assertEqual([r["same_as"] for r in recs], [None, "jobbank_dk:3167658"])
        self.assertIn("1 also on jobbank.dk", err)

    def test_the_other_sitemap_unread_is_partial_not_silence(self):
        recs, err, code, _ = run("jobbank", {J + "/job/": jpage(PLAIN), J + "/sitemap/xml/jobs/": sitemap(J, "3172157")})
        self.assertEqual((len(recs), code), (1, 6))
        self.assertIn("`same_as` cannot be set", err)


class TheWalk(unittest.TestCase):
    MAPS = {S + "/sitemap/xml/jobs/": sitemap(S, "1"), J + "/sitemap/xml/jobs/": sitemap(J, "3172157", "3171317", "3176617")}

    def test_it_follows_the_pager_to_its_end_and_counts_repeats(self):
        recs, err, code, asked = run("jobbank", dict(self.MAPS, **{
            J + "/job/": jpage(PLAIN, last=3), J + "/job?&page=2": jpage(PLAIN, MIXED, last=3), J + "/job?&page=3": jpage(PHD, last=3)}))
        self.assertEqual([r["id"] for r in recs], ["3172157", "3171317", "3176617"])
        self.assertEqual(code, 0, err)
        self.assertEqual([u for u in asked if "/job" in u and "sitemap" not in u], [J + "/job/", J + "/job?&page=2", J + "/job?&page=3"])
        self.assertIn("3 page(s) of 3, 3 distinct advert(s), the list states 11351; **3 emitted**", err)
        self.assertIn("1 repeat(s) of an id", err)
        self.assertIn("0 id(s) of the board's own sitemap not met on the list", err)
        self.assertNotIn("read once more", err)

    def test_what_slipped_between_two_pages_is_found_by_reading_them_again(self):
        """Live on 2026-12-10: 47 adverts came twice (pages 138 to 148) and 47 others of the same days never came."""
        own = {J + "/sitemap/xml/jobs/": sitemap(J, "3172157", "3171317", "3176617", "3175359")}
        pages = {J + "/job/": jpage(PHD, last=4), J + "/job?&page=2": [jpage(PLAIN, last=4), jpage(EVENT, last=4)],
                 J + "/job?&page=3": jpage(PLAIN, last=4), J + "/job?&page=4": jpage(MIXED, last=4)}
        recs, err, code, asked = run("jobbank", dict(self.MAPS, **dict(own, **pages)))
        self.assertEqual([r["id"] for r in recs], ["3176617", "3172157", "3171317", "3175359"])
        self.assertEqual((code, asked[-2:]), (0, [J + "/job?&page=2", J + "/job?&page=3"]))
        self.assertIn("4 page(s) of 4, 4 distinct", err)
        self.assertIn("2 page(s) read once more around them, 1 advert(s) found so. 0 id(s) of the board's own sitemap not met", err)

    def test_what_is_still_missing_is_printed_and_the_own_sitemap_unread_is_partial(self):
        own = J + "/sitemap/xml/jobs/"
        recs, err, code, asked = run("jobbank", dict(self.MAPS, **{J + "/job/": jpage(PLAIN), own: sitemap(J, "3172157", "77")}))
        self.assertEqual((len(recs), code, asked[-1]), (1, 0, own))
        self.assertIn("1 id(s) of the board's own sitemap not met on the list", err)
        self.assertEqual(run("jobbank", dict(self.MAPS, **{J + "/job/": jpage(PLAIN), own: 500}))[2], 6)

    def test_the_end_moves_with_the_pager(self):
        recs, err, code, asked = run("sosu", {
            S + "/job/": spage(S_DATED, last=2), S + "/job/?page=2": spage(S_AGENCY, last=3), S + "/job/?page=3": spage(S_ASAP, last=3),
            S + "/job/?kategori=2": spage(S_TRAINEE), J + "/sitemap/xml/jobs/": sitemap(J, "1"), S + "/sitemap/xml/jobs/": sitemap(S, "2415341")})
        self.assertEqual((len(recs), code), (3, 0), err)

    def test_a_page_that_fails_once_is_asked_again_and_twice_is_partial(self):
        pages = dict(self.MAPS, **{J + "/job/": jpage(PLAIN, last=3), J + "/job?&page=2": [503, jpage(MIXED, last=3)], J + "/job?&page=3": jpage(PHD, last=3)})
        recs, err, code, _ = run("jobbank", pages)
        self.assertEqual((len(recs), code), (3, 0), err)
        pages[J + "/job?&page=2"] = 503
        recs, err, code, asked = run("jobbank", pages)
        self.assertEqual((len(recs), code), (2, 6))
        self.assertEqual(asked.count(J + "/job?&page=2"), 2)
        self.assertIn("PARTIAL: 1 page(s) not read", err)

    def test_a_refusal_stops_the_walk_and_is_not_asked_twice(self):
        recs, err, code, asked = run("jobbank", dict(self.MAPS, **{J + "/job/": jpage(PLAIN, last=4), J + "/job?&page=2": 429}))
        self.assertEqual((len(recs), code), (1, 6))
        self.assertEqual(asked[-1], J + "/job?&page=2")
        self.assertIn("PARTIAL: 3 page(s) not read — stopped at page 2: HTTP 429", err)

    def test_the_stops_are_printed(self):
        recs, err, code, asked = run("jobbank", dict(self.MAPS, **{J + "/job/": jpage(PLAIN, MIXED, last=3), J + "/job?&page=2": jpage(PHD, last=3)}),
                                     pages=2, limit=1)
        self.assertEqual((len(recs), code), (1, 0))
        self.assertIn("(stopped by `--pages`)", err)
        self.assertIn("2 open advert(s) not printed: stopped by `--limit`", err)
        self.assertNotIn("not met on the list", err)
        self.assertNotIn(J + "/job?&page=3", asked)

    def test_a_changed_page_is_a_misreading_never_an_empty_board(self):
        for body in (J_HEAD, jpage(PLAIN.replace("job-item-container", "advert")), jpage(PLAIN.replace("job-header", "h"))):
            recs, err, code, _ = run("jobbank", dict(self.MAPS, **{J + "/job/": body}))
            self.assertEqual((recs, code), ([], 6))
            self.assertIn("not an empty board", err)
        recs, err, code, _ = run("jobbank", dict(self.MAPS, **{J + "/job/": 500}))
        self.assertEqual((recs, code), ([], 6))

    def test_one_card_that_does_not_read_is_said(self):
        recs, err, code, _ = jobbank(PLAIN, MIXED.replace("job-teaser", "t"))
        self.assertEqual((len(recs), code), (1, 6))
        self.assertIn("1 card(s) not read", err)

    def test_no_total_is_said(self):
        self.assertIn("the list states 11351", jobbank(PLAIN)[1])
        _, err, _, _ = run("jobbank", dict(self.MAPS, **{J + "/job/": PLAIN}))
        self.assertIn("the list states no total", err)


class AContactInATitleIsWithheldAndSaid(unittest.TestCase):
    def title(self, t):
        r = jobbank(PLAIN.replace("Miljøsagsbehandler indenfor jordområdet", t))[0][0]
        return r["title"], r["withheld_fields"], r["contacts_withheld"]

    def test_a_number_and_an_address(self):
        self.assertEqual(self.title("Kok søges, ring 12 34 56 78"), ("Kok søges, ring [telephone withheld]", ["title:telephone"], True))
        self.assertEqual(self.title("Kok +46 70 123 45 67"), ("Kok [telephone withheld]", ["title:telephone"], True))
        for t in ("12345678", "1234 5678", "12 345 678", "+45 12 34 56 78", "123 45 678", "070-123 45 67", "0912345678"):
            self.assertEqual(self.title("Kok " + t)[0], "Kok [telephone withheld]", t)
        self.assertEqual(self.title("Kok, navn@example.dk"), ("Kok, [e-mail withheld]", ["title:e-mail"], True))

    def test_what_is_not_a_number(self):
        for t in ("300164 - Respiratorisk afløser", "Elev med start 01.02.2027", "Barselsvikar 01.02.2027 - 31.12.2027", "Vikar 2026-2027",
                  "Mechanical Technician (TE-VSC-SCC-2026-212-GRAE)", "Afdeling 8001-03-01-i-4", "PhD scholarship (MultiMAM-101309938, DC-2)"):
            self.assertEqual(self.title(t), (t, None, None))


class TheRulesAreAskedFirst(unittest.TestCase):
    def ask(self, verdict, url=J + "/job/"):
        mod, sent = load(), []
        mod.robots_allowed = lambda host, path, agents=None: {"allowed": verdict, "reason": "the test's rule"}
        mod._gated.urlopen, kept = (lambda *a, **k: sent.append(a)), mod._gated.urlopen
        try:
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch(url)
        finally:
            mod._gated.urlopen = kept
        return e.exception.code, sent

    def test_a_refusal_and_unknown_rules_stop_before_any_request(self):
        self.assertEqual(self.ask(False), (7, []))
        self.assertEqual(self.ask(None), (8, []))

    def test_another_host_is_never_asked(self):
        self.assertEqual(self.ask(True, "https://example.dk/job/"), (7, []))


if __name__ == "__main__":
    unittest.main()
