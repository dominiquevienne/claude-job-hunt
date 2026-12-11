"""infoPraca (#2046): `skills/job-scan/scripts/infopraca.py`. No network.

`CARD`, `GROUP`, `COUNT`, `REGION`, `LD` and `PAGER` are VERBATIM from pages served on 2026-12-10 to
Claude-User (`/praca` at 07:16:18Z, `/praca?pg=300` at 07:16:34Z, `/praca?rg=podlaskie` at 07:37:40Z;
`REGION` is the region filter's entry for podlaskie), with three cuts: drawings the script does not
read are emptied, blank lines are dropped, and `LD` keeps the first of its 10 adverts. They name no
person, telephone or e-mail, so nothing was replaced."""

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

COUNT = """<h2 class="search-page__results-count">
            15544 oferty pracy
          </h2>"""
REGION = """<a href="/praca?rg=podlaskie"
     class="search-page__filter-dropdown-item">
    <span class="checkbox size-sm">
      <input type="checkbox"
             class="checkbox__input"
             id="provinces_filter_16"
             name="rg"
             value="podlaskie"
             data-action="filter-accordion#submitFilter"
             data-url-checked="/praca?rg=podlaskie"
             data-url-unchecked="/praca" />
      <span class="checkbox__control">
        <span class="checkbox__control-icon">
          <svg></svg>
        </span>
      </span>
    </span>
    <span class="search-page__filter-dropdown-label">podlaskie</span>
      <span class="badge color-gray">433</span>
  </a>"""
PAGER = """<a class="button-group__btn" aria-label="Page 25" href="/praca?pg=25&amp;rg=podlaskie">"""
LD = """<script type="application/ld+json">{"@context":"https://schema.org","@type":"ItemList","numberOfItems":15544,"itemListElement":[{"@type":"ListItem","position":1,"item":{"@type":"JobPosting","title":"Projektant / Projektantka sieci elektroenergetycznych ","description":"Stanowisko: Projektant / Projektantka sieci elektroenergetycznych. Wynagrodzenie: 9000.00 - 14000.00 PLN miesięcznie. Korzyści: system premiowy, możliwość zdobycia praktyki zawodowej, udział w szkoleniach branżowych, wyjazdy integracyjne, dofinansowanie karty MultiSport, ubezpieczenie grupowe.","datePosted":"2026-11-20T07:46:38+01:00","validThrough":"2026-12-11T07:46:38+01:00","employmentType":"Pełny etat","hiringOrganization":{"@type":"Organization","name":"JAMP Elektroenergetyka Sp. z o.o. "},"jobLocation":{"@type":"Place","address":{"@type":"PostalAddress","addressLocality":"Warszawa","addressRegion":"mazowieckie","addressCountry":"PL"}},"directApply":true,"url":"https://www.infopraca.pl/praca/projektant-projektantka-sieci-elektroenergetycznych/warszawa/18337152","occupationalCategory":"Energetyka / Odnawialne źródła energii","baseSalary":{"@type":"MonetaryAmount","currency":"PLN","value":{"@type":"QuantitativeValue","minValue":"9000.0","maxValue":"14000.0","unitText":"MONTHLY"}}}}]}</script>"""
CARD = """<article class="job-card"
     data-controller="job-card"
     data-job-card-job-offer-id-value="18337152"
     data-job-card-saved-job-id-value="0"
     data-job-card-favorited-value="false"
     data-job-card-logged-in-value="false"
     data-job-card-save-path-value="/candidate/saved-jobs/18337152"
     data-job-card-sign-up-path-value="/kandydat/zarejestruj-sie?check_login_cookie=true"
     data-job-card-saved-message-value="Oferta została dodana do ulubionych"
     data-job-card-removed-message-value="Oferta została usunięta z ulubionych">
  <div class="job-card__header">
    <div class="job-card__logo">
      <img class="job-card__logo-img" alt="JAMP Elektroenergetyka Sp. z o.o. " loading="lazy" src="/logo/708022-0/v/20190517143228" />
    </div>
    <div class="job-card__info">
      <p class="job-card__company">JAMP Elektroenergetyka Sp. z o.o. </p>
      <h3 class="job-card__title">
        <a class="job-card__title-link" href="/praca/projektant-projektantka-sieci-elektroenergetycznych/warszawa/18337152">Projektant / Projektantka sieci elektroenergetycznych </a>
      </h3>
    </div>
    <div class="job-card__actions">
      <button type="button"
              class="job-card__favorite-button "
              aria-label="Dodaj do ulubionych"
              data-job-card-target="favoriteButton"
              data-action="click->job-card#toggleFavorite">
        <svg></svg>
      </button>
    </div>
  </div>
  <div class="job-card__meta">
    <span class="job-card__meta-item">
      <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" role="img">
 <path d="M12 12.5C13.6569 12.5 15 11.1569 15 9.5C15 7.84315 13.6569 6.5 12 6.5C10.3431 6.5 9 7.84315 9 9.5C9 11.1569 10.3431 12.5 12 12.5Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path>
 <path d="M12 22C14 18 20 15.4183 20 10C20 5.58172 16.4183 2 12 2C7.58172 2 4 5.58172 4 10C4 15.4183 10 18 12 22Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path>
 </svg>
      Warszawa, mazowieckie
    </span>
      <span class="job-card__meta-item">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" role="img">
<g clip-path="url(#clip0_clock)">
<path d="M12 6V12L16 14M22 12C22 17.5228 17.5228 22 12 22C6.47715 22 2 17.5228 2 12C2 6.47715 6.47715 2 12 2C17.5228 2 22 6.47715 22 12Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path>
</g>
<defs>
<clipPath id="clip0_clock">
<rect width="24" height="24" fill="white"></rect>
</clipPath>
</defs>
</svg>
        Pełny etat
      </span>
      <span class="job-card__meta-item">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20" fill="none" role="img">
  <path d="M4.99935 9.16683V12.5002M14.9993 7.50016V10.8335M14.166 3.3335C16.2066 3.3335 17.3103 3.6458 17.8594 3.88803C17.9326 3.92029 17.9691 3.93642 18.0747 4.03714C18.1379 4.09751 18.2534 4.27466 18.2831 4.3569C18.3327 4.49411 18.3327 4.56911 18.3327 4.71911V13.6761C18.3327 14.4334 18.3327 14.8121 18.2191 15.0067C18.1036 15.2047 17.9922 15.2967 17.776 15.3728C17.5634 15.4476 17.1343 15.3652 16.2762 15.2003C15.6755 15.0849 14.9631 15.0002 14.166 15.0002C11.666 15.0002 9.16602 16.6668 5.83268 16.6668C3.79209 16.6668 2.6884 16.3545 2.13925 16.1123C2.06612 16.08 2.02955 16.0639 1.92402 15.9632C1.86075 15.9028 1.74528 15.7257 1.71557 15.6434C1.66602 15.5062 1.66602 15.4312 1.66602 15.2812L1.66602 6.32421C1.66602 5.5669 1.66602 5.18825 1.77958 4.99362C1.8951 4.79563 2.00651 4.70359 2.22273 4.62751C2.4353 4.55271 2.86438 4.63515 3.72254 4.80004C4.3232 4.91545 5.03558 5.00016 5.83268 5.00016C8.33268 5.00016 10.8327 3.3335 14.166 3.3335ZM12.0827 10.0002C12.0827 11.1508 11.1499 12.0835 9.99935 12.0835C8.84876 12.0835 7.91602 11.1508 7.91602 10.0002C7.91602 8.84957 8.84876 7.91683 9.99935 7.91683C11.1499 7.91683 12.0827 8.84957 12.0827 10.0002Z" stroke="currentColor" stroke-width="1.66667" stroke-linecap="round" stroke-linejoin="round"></path>
</svg>
        9 000PLN - 14 000PLN / Miesięcznie (Brutto)
      </span>
  </div>
  <div class="job-card__body">
    <p class="job-card__description" data-job-card-target="description">
      Stanowisko: Projektant / Projektantka sieci elektroenergetycznych. Wynagrodzenie: 9000.00 - 14000.00 PLN miesięcznie. Korzyści: system premiowy, możliwość zdobycia praktyki zawodowej, udział w szkoleniach branżowych, wyjazdy integracyjne, dofinansowanie karty MultiSport, ubezpieczenie grupowe.
    </p>
  </div>
  <div class="job-card__show-more" data-job-card-target="showMore">
    <button type="button"
            class="job-card__show-more-button"
            data-action="click->job-card#toggle"
            aria-label="Pokaż więcej">
          <span>Pokaż więcej</span>
      <svg></svg>
    </button>
  </div>
  <div class="job-card__footer">
    <div class="job-card__badges">
    </div>
      <time class="job-card__date" datetime="2026-12-10T08:00:08+01:00">
        <svg></svg>
        Ostatnia aktualizacja: Dzisiaj
      </time>
  </div>
</article>"""
GROUP = """<article class="job-card"
     data-controller="job-card"
     data-job-card-job-offer-id-value="18343438"
     data-job-card-saved-job-id-value="0"
     data-job-card-favorited-value="false"
     data-job-card-logged-in-value="false"
     data-job-card-save-path-value="/candidate/saved-jobs/18343438"
     data-job-card-sign-up-path-value="/kandydat/zarejestruj-sie?check_login_cookie=true"
     data-job-card-saved-message-value="Oferta została dodana do ulubionych"
     data-job-card-removed-message-value="Oferta została usunięta z ulubionych">
  <div class="job-card__header">
    <div class="job-card__logo">
      <img class="job-card__logo-img" alt="Sternjob" loading="lazy" src="/logo/1064363-0/v/20251021111650" />
    </div>
    <div class="job-card__info">
      <p class="job-card__company">Sternjob</p>
      <h3 class="job-card__title">
        <a class="job-card__title-link" href="/praca/kierowca-c-e/niemcy/18343438">Kierowca C+E</a>
      </h3>
    </div>
    <div class="job-card__actions">
      <button type="button"
              class="job-card__favorite-button "
              aria-label="Dodaj do ulubionych"
              data-job-card-target="favoriteButton"
              data-action="click->job-card#toggleFavorite">
        <svg></svg>
      </button>
    </div>
  </div>
  <div class="job-card__meta">
    <span class="job-card__meta-item">
      <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" role="img">
 <path d="M12 12.5C13.6569 12.5 15 11.1569 15 9.5C15 7.84315 13.6569 6.5 12 6.5C10.3431 6.5 9 7.84315 9 9.5C9 11.1569 10.3431 12.5 12 12.5Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path>
 <path d="M12 22C14 18 20 15.4183 20 10C20 5.58172 16.4183 2 12 2C7.58172 2 4 5.58172 4 10C4 15.4183 10 18 12 22Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path>
 </svg>
      Niemcy, zagranica
    </span>
      <span class="job-card__meta-item">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" role="img">
<g clip-path="url(#clip0_clock)">
<path d="M12 6V12L16 14M22 12C22 17.5228 17.5228 22 12 22C6.47715 22 2 17.5228 2 12C2 6.47715 6.47715 2 12 2C17.5228 2 22 6.47715 22 12Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></path>
</g>
<defs>
<clipPath id="clip0_clock">
<rect width="24" height="24" fill="white"></rect>
</clipPath>
</defs>
</svg>
        Pełny etat
      </span>
  </div>
    <div class="job-card__locations-wrapper" data-job-card-target="locationsWrapper">
      <button type="button"
              class="job-card__locations-toggle"
              data-action="click->job-card#toggleLocations">
        <span>Zobacz więcej lokalizacji</span>
        <svg></svg>
      </button>
      <div class="job-card__locations-dropdown" data-job-card-target="locationsDropdown">
          <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343438"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/niemcy/18343438">
    <span class="job-card__location-name">Niemcy, zagranica</span>
    <svg></svg>
</a></div>
          <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343439"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/szczecin/18343439">
    <span class="job-card__location-name">Szczecin, zachodniopomorskie</span>
    <svg></svg>
</a></div>
          <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343440"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/poznan/18343440">
    <span class="job-card__location-name">Poznań, wielkopolskie</span>
    <svg></svg>
</a></div>
          <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343441"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/gorzow-wielkopolski/18343441">
    <span class="job-card__location-name">Gorzów Wielkopolski, lubuskie</span>
    <svg></svg>
</a></div>
          <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343442"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/warszawa/18343442">
    <span class="job-card__location-name">Warszawa, mazowieckie</span>
    <svg></svg>
</a></div>
      </div>
    </div>
    <button type="button"
            class="job-card__locations-toggle-mobile"
            data-action="click->job-card#openLocationsModal">
      <span>Zobacz więcej lokalizacji</span>
    </button>
  <div class="job-card__body">
    <p class="job-card__description" data-job-card-target="description">
      Kierowca C+E - System 2/2. Wynagrodzenie: 2.268€ Netto na 1 klasie podatku (transport krajowy) oraz 2.110€/2.230€ Netto (transport międzynarodowy). Umowa niemiecka. Shuttle-Service z Warszawy/Poznania do Gelsenkirchen za darmo. Transport po Niemczech i Europie. Prowadzenie zestawów Naczepa i TANDEM MB/MAN. Komunikacja z dyspozytorem w języku polskim, niemieckim lub angielskim. Spanie w aucie!
    </p>
  </div>
  <div class="job-card__show-more" data-job-card-target="showMore">
    <button type="button"
            class="job-card__show-more-button"
            data-action="click->job-card#toggle"
            aria-label="Pokaż więcej">
          <span>Pokaż więcej</span>
      <svg></svg>
    </button>
  </div>
  <div class="job-card__footer">
    <div class="job-card__badges">
        <span class="badge size-md variant-modern">
  <svg></svg>
  CV niewymagane
</span>
    </div>
      <time class="job-card__date" datetime="2026-12-07T08:08:50+01:00">
        <svg></svg>
        Ostatnia aktualizacja: 3 dni temu
      </time>
  </div>
    <div class="modal fade job-card__locations-modal"
         data-job-card-target="locationsModal"
         tabindex="-1"
         aria-label="Lokalizacje">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Lokalizacje</h5>
            <button type="button"
                    class="btn-close"
                    data-bs-dismiss="modal"
                    aria-label="Zamknij"></button>
          </div>
          <div class="modal-body">
              <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343438"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/niemcy/18343438">
    <span class="job-card__location-name">Niemcy, zagranica</span>
    <svg></svg>
</a></div>
              <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343439"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/szczecin/18343439">
    <span class="job-card__location-name">Szczecin, zachodniopomorskie</span>
    <svg></svg>
</a></div>
              <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343440"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/poznan/18343440">
    <span class="job-card__location-name">Poznań, wielkopolskie</span>
    <svg></svg>
</a></div>
              <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343441"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/gorzow-wielkopolski/18343441">
    <span class="job-card__location-name">Gorzów Wielkopolski, lubuskie</span>
    <svg></svg>
</a></div>
              <div class="job-card__location-item">
  <button type="button"
          class="job-card__location-star-btn "
          data-action="click->job-card#toggleLocationFavorite"
          data-offer-id="18343442"
          data-saved-job-id="0"
          aria-label="Dodaj do ulubionych">
    <span class="job-card__location-star job-card__location-star--empty">
      <svg></svg>
    </span>
    <span class="job-card__location-star job-card__location-star--filled">
      <svg></svg>
    </span>
  </button>
  <a class="job-card__location-link" href="/praca/kierowca-c-e/warszawa/18343442">
    <span class="job-card__location-name">Warszawa, mazowieckie</span>
    <svg></svg>
</a></div>
          </div>
        </div>
      </div>
    </div>
</article>"""

TODAY = datetime.date(2026, 12, 10)


def load(gated=False):
    spec = importlib.util.spec_from_file_location("_t2046_infopraca", os.path.join(SCRIPTS, "infopraca.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not gated:
        mod.gate = lambda url: None
    return mod


def card(n, title=None, place=None, updated=None, cut=None):
    """The real card under another id, with one served value changed at a time."""
    out = CARD.replace("18337152", str(n))
    for old, new in ((">Projektant / Projektantka sieci elektroenergetycznych </a>", title and f">{title}</a>"),
                     ("Warszawa, mazowieckie", place),
                     ('datetime="2026-12-10T', updated and f'datetime="{updated}T'), (cut, "")):
        if old is not None and new is not None:
            assert out.count(old) == 1, (old, out.count(old))
            out = out.replace(old, new)
    return out


def page(*cards, last=1, stated=None, ld="", rg="podlaskie"):
    return (COUNT.replace("15544", str(stated if stated is not None else 15544)) + ld + "".join(cards)
            + (PAGER.replace("pg=25", f"pg={last}").replace("podlaskie", rg) if last > 1 else ""))


def home(stated=None, **counts):
    """`/praca` as the script reads it: the total, the region filter, and cards it must not take from here."""
    return (page(card(999), last=1, stated=sum(counts.values()) if stated is None else stated)
            + "".join(REGION.replace("podlaskie", k).replace("433", str(n)) for k, n in counts.items()))


class InfoPraca(unittest.TestCase):

    def setUp(self):
        self.m = load()

    def run_list(self, bodies, served=None, first=None, count=433, **kw):
        """One region, podlaskie. `bodies`: {n: html or HTTP code}, or {(region, n): …} with `first` as the home page;
        `served`: {n: the page number that really answers}."""
        sent = []

        def get(url):
            sent.append(url)
            q = dict(kv.split("=") for kv in url.split("?")[1].split("&")) if "?" in url else {}
            if not q:
                body = home(podlaskie=count) if first is None else first
                return (200, body, url) if isinstance(body, str) else (body, "", url)
            n = int(q.get("pg", 1))
            at = (served or {}).get(n, n)
            body = bodies.get((q["rg"], at), bodies.get(at, 404))
            final = self.m.BASE + "/praca?" + (f"pg={at}&" if at > 1 else "") + "rg=" + q["rg"]
            return (200, body, final) if isinstance(body, str) else (body, "", final)
        args = argparse.Namespace(**{"max_age": 60, "pages": None, "limit": None, **kw})
        out, err, code = io.StringIO(), io.StringIO(), 0
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.m.cmd_list(args, get=get, today=TODAY)
            except SystemExit as e:
                code = e.code or 0
        return code, [json.loads(l) for l in out.getvalue().splitlines()], err.getvalue(), sent

    def test_the_real_card_and_its_jobposting_read_exactly(self):
        code, recs, err, _ = self.run_list({1: page(CARD, ld=LD)}, count=1)
        self.assertEqual(recs, [{
            "source": "infopraca", "country": "PL", "ledger_id": "infopraca:18337152", "id": "18337152",
            "url": "https://www.infopraca.pl/praca/projektant-projektantka-sieci-elektroenergetycznych/warszawa/18337152",
            "title": "Projektant / Projektantka sieci elektroenergetycznych", "employer": "JAMP Elektroenergetyka Sp. z o.o.",
            "place": "Warszawa, mazowieckie", "working_time": "Pełny etat",
            "salary": "9 000PLN - 14 000PLN / Miesięcznie (Brutto)",
            "updated": "2026-12-10", "posted": "2026-11-20", "closes": "2026-12-11"}])
        self.assertEqual(tuple(recs[0]), self.m.KEEP)
        self.assertEqual(code, 0)
        self.assertIn("**1 emitted** over 1 page(s) of 1 region(s), 1 card(s) and 1 distinct advert(s); the site states 1;", err)
        self.assertNotIn("not met", err)

    def test_an_advert_without_a_jobposting_is_emitted_and_takes_no_neighbours_dates(self):
        code, recs, err, _ = self.run_list({1: page(CARD, card(2), ld=LD)}, count=2)
        self.assertEqual([(r["id"], r["posted"], r["closes"]) for r in recs],
                         [("18337152", "2026-11-20", "2026-12-11"), ("2", None, None)])
        self.assertEqual(recs[1]["employer"], "JAMP Elektroenergetyka Sp. z o.o.")

    def test_every_place_of_a_grouped_card_is_its_own_advert(self):
        code, recs, err, _ = self.run_list({1: page(GROUP)}, count=5)
        self.assertEqual([(r["id"], r["place"], r["country"]) for r in recs], [
            ("18343438", "Niemcy, zagranica", "DE"), ("18343439", "Szczecin, zachodniopomorskie", "PL"),
            ("18343440", "Poznań, wielkopolskie", "PL"), ("18343441", "Gorzów Wielkopolski, lubuskie", "PL"),
            ("18343442", "Warszawa, mazowieckie", "PL")])
        self.assertEqual(recs[1]["url"], "https://www.infopraca.pl/praca/kierowca-c-e/szczecin/18343439")
        self.assertEqual({(r["title"], r["employer"], r["working_time"], r["salary"]) for r in recs},
                         {("Kierowca C+E", "Sternjob", "Pełny etat", None)})
        self.assertIn("1 card(s) and 5 distinct advert(s)", err)
        self.assertIn("0 repeat(s)", err)

    def test_the_country_is_read_from_the_place_and_never_from_the_jobposting(self):
        # `addressCountry` is PL on the site's adverts «Niemcy, zagranica» (advert 18343438).
        for place, want in (("Niemcy, Hanower, zagranica", "DE"), ("Oss / Holandia, zagranica", "NL"),
                            ("Szwajcaria, zagranica", "CH"), ("Myślibórz , zachodniopomorskie", "PL"),
                            ("Amsterdam, zagranica", None), ("Niemcy / Holandia, zagranica", None),
                            ("zagranica", None), ("Niemcy, lubuskie", None), ("Warszawa", None), ("Niemcy", None),
                            ("Daniany, zagranica", None), (None, None)):
            self.assertEqual(self.m.country_of(place), want, place)
        abroad = CARD.replace("Warszawa, mazowieckie", "Utrecht, zagranica")
        self.assertIn('"addressCountry":"PL"', LD)
        code, recs, err, _ = self.run_list({1: page(abroad, ld=LD)}, count=1)
        self.assertEqual((recs[0]["country"], recs[0]["posted"]), (None, "2026-11-20"))
        self.assertIn("no country established: 1;", err)

    def test_every_region_is_walked_by_its_own_pager_and_repeats_are_counted_once(self):
        code, recs, err, sent = self.run_list({
            ("zagranica", 1): page(card(1), card(2), last=2, rg="zagranica"), ("zagranica", 2): page(card(2), card(3), last=3, rg="zagranica"),
            ("zagranica", 3): page(card(4), last=3, rg="zagranica"), ("podlaskie", 1): page(card(4), card(5))},
            first=home(zagranica=40, podlaskie=2))
        B = "https://www.infopraca.pl/praca"
        self.assertEqual(sent, [B, B + "?rg=zagranica", B + "?pg=2&rg=zagranica", B + "?pg=3&rg=zagranica", B + "?rg=podlaskie"])
        self.assertEqual([r["id"] for r in recs], ["1", "2", "3", "4", "5"])
        self.assertIn("over 4 page(s) of 2 region(s)", err)
        self.assertIn("2 repeat(s) of an id already read", err)
        self.assertEqual(code, 0)

    def test_a_pager_for_another_region_is_not_this_ones(self):
        code, recs, err, sent = self.run_list({1: page(card(1), last=9, rg="lubelskie")})
        self.assertEqual((code, len(sent)), (self.m.EXIT_PARTIAL, 2))
        self.assertIn("the pager changed", err)

    def test_a_region_beyond_the_window_is_said_to_be_cut(self):
        code, recs, err, _ = self.run_list({1: page(card(1), last=2), 2: page(card(2), last=2)}, count=10001)
        self.assertEqual((code, len(recs)), (self.m.EXIT_PARTIAL, 2))
        self.assertIn("podlaskie: states 10001, and the site serves no list beyond 10000 cards", err)
        code, recs, err, _ = self.run_list({1: page(card(1), last=2), 2: page(card(2), last=2)}, count=10000)
        self.assertEqual(code, 0)

    def test_regions_that_do_not_add_up_to_the_total_are_said(self):
        code, recs, err, _ = self.run_list({1: page(card(1))}, first=home(stated=9, podlaskie=1))
        self.assertIn("the 1 regions state 1 in sum and the whole list 9", err)
        self.assertIn("the site states 9", err)
        self.assertIn("8 stated advert(s) not met on the pages read", err)

    def test_an_empty_region_is_not_an_unread_one(self):
        code, recs, err, _ = self.run_list({("opolskie", 1): page(stated=0), ("podlaskie", 1): page(card(1))},
                                           first=home(opolskie=0, podlaskie=1))
        self.assertEqual((code, len(recs)), (0, 1))

    def test_a_last_page_that_redirects_to_the_one_before_is_the_end(self):
        pages = {1: page(card(1), last=3), 2: page(card(2), last=3)}
        code, recs, err, sent = self.run_list(pages, served={3: 2})
        self.assertEqual((code, len(recs), len(sent)), (0, 2, 4))
        self.assertIn("podlaskie page 3 redirects to page 2, already read: the end of this list", err)
        self.assertIn("0 repeat(s)", err)

    def test_a_redirect_further_back_is_not_the_end(self):
        pages = {1: page(card(1), last=4), 2: page(card(2), last=4)}
        code, recs, err, sent = self.run_list(pages, served={3: 1})
        self.assertEqual((code, len(recs), len(sent)), (self.m.EXIT_PARTIAL, 2, 4))
        self.assertIn("unread: 1 page(s) ['podlaskie page 3']", err)

    def test_no_stated_total_is_said(self):
        code, recs, err, _ = self.run_list({1: page(card(1))}, first=REGION.replace("433", "1"))
        self.assertEqual((code, len(recs)), (0, 1))
        self.assertIn("no total is stated", err)

    def test_closed_old_and_undated(self):
        closed = LD.replace("2026-12-11T", "2026-12-09T")
        code, recs, err, _ = self.run_list({1: page(CARD, ld=closed)}, count=1)
        self.assertEqual(recs, [])
        self.assertIn("1 closed by their own date", err)
        code, recs, err, _ = self.run_list({1: page(CARD, ld=LD.replace("2026-12-11T", "2026-12-10T"))}, count=1)
        self.assertEqual(len(recs), 1)      # closing today is still open
        time_tag = CARD[CARD.index('<time class="job-card__date"'):CARD.index("</time>") + 7]
        code, recs, err, _ = self.run_list({1: page(card(1, updated="2026-10-10"), card(2, updated="2026-10-11"),
                                                    card(3, cut=time_tag), card(4, updated="2026-13-45"))}, count=4)
        self.assertEqual([(r["id"], r["updated"]) for r in recs], [("2", "2026-10-11"), ("3", None), ("4", None)])
        self.assertIn("1 with no closing date and not updated since 2026-10-11", err)
        self.assertIn("emitted undated: 2;", err)

    def test_an_open_closing_date_keeps_an_advert_last_updated_long_ago(self):
        old = CARD.replace('datetime="2026-12-10T', 'datetime="2026-08-01T')
        code, recs, err, _ = self.run_list({1: page(old, ld=LD)}, count=1)
        self.assertEqual([r["updated"] for r in recs], ["2026-08-01"])

    def test_titles_that_are_not_jobs_are_counted_apart_and_jobs_about_them_are_kept(self):
        out = ["Przetarg nieograniczony na dostawy", "Stypendium doktoranckie", "Szukam pracy jako kierowca",
               "Modelka - czat erotyczny"]
        kept = ["Specjalista ds. przetargów", "Doradca ds. dotacji", "Szukamy kierowcy", "Opiekunka w Essex",
                "Asystent ds. ofert (przetarg publiczny)"]
        code, recs, err, _ = self.run_list({1: page(*[card(i + 1, title=t) for i, t in enumerate(out + kept)])}, count=9)
        self.assertEqual([r["title"] for r in recs], kept)
        self.assertIn("1 by title (adult), 1 by title (grant), 1 by title (looking for work), 1 by title (tender)", err)

    def test_an_unread_page_is_partial_named_and_passed_over(self):
        code, recs, err, sent = self.run_list({1: page(card(1), last=3), 2: 500, 3: page(card(3), last=3)})
        self.assertEqual((code, [r["id"] for r in recs], len(sent)), (self.m.EXIT_PARTIAL, ["1", "3"], 4))
        self.assertIn("podlaskie page 2: HTTP 500, no card read; not read", err)
        self.assertIn("unread: 1 page(s) ['podlaskie page 2']", err)

    def test_the_walk_stops_at_a_refusal_and_after_three_pages_in_a_row(self):
        code, recs, err, sent = self.run_list({1: page(card(1), last=9), 2: 403})
        self.assertEqual((code, len(sent)), (self.m.EXIT_PARTIAL, 3))
        self.assertIn("stopped at podlaskie page 2: the host refuses", err)
        code, recs, err, sent = self.run_list({1: page(card(1), last=9), 2: 0, 3: 0, 4: 0})
        self.assertEqual((code, len(sent)), (self.m.EXIT_PARTIAL, 5))
        self.assertIn("3 pages in a row unread", err)
        code, recs, err, sent = self.run_list({}, first=403)
        self.assertEqual((code, recs), (self.m.EXIT_REFUSED, []))

    def test_changed_markup_is_a_misreading_never_an_empty_board(self):
        for broken in (page(CARD.replace("job-card__title-link", "x")), page(CARD.replace("M12 12.5C13.6569", "M1 1")),
                       "<html></html>"):
            code, recs, err, _ = self.run_list({1: broken})
            self.assertEqual((code, recs), (self.m.EXIT_PARTIAL, []))
            self.assertIn("podlaskie page 1: HTTP 200, no card", err)
        code, recs, err, _ = self.run_list({}, first=page(CARD))
        self.assertEqual((code, recs), (self.m.EXIT_PARTIAL, []))
        self.assertIn("a misreading, not an empty board", err)
        self.assertEqual(self.run_list({}, first=500)[0], self.m.EXIT_BROKEN)

    def test_an_advert_linked_in_an_unknown_shape_is_named(self):
        code, recs, err, _ = self.run_list({1: page(card(1), '<a href="/praca/spawacz/lodz/77">Spawacz</a>')}, count=2)
        self.assertEqual((code, len(recs)), (self.m.EXIT_PARTIAL, 1))
        self.assertIn("unread: 0 page(s), 1 advert(s)", err)

    def test_limit_and_pages_are_said_as_stops(self):
        pages = {1: page(card(1), card(2), last=2), 2: page(card(3), last=2)}
        code, recs, err, sent = self.run_list(pages, limit=1)
        self.assertEqual((code, len(recs), len(sent)), (0, 1, 2))
        self.assertIn("stopped by --limit 1 in podlaskie page 1", err)
        code, recs, err, sent = self.run_list(pages, pages=1)
        self.assertEqual((code, len(recs), len(sent)), (0, 2, 2))
        self.assertIn("stopped by --pages 1 in podlaskie, page 2", err)

    def test_a_missing_employer_is_emitted_and_counted(self):
        code, recs, err, _ = self.run_list({1: page(card(1), card(2, cut='<p class="job-card__company">JAMP Elektroenergetyka '
                                                                        'Sp. z o.o. </p>'))}, count=2)
        self.assertIsNone(recs[1]["employer"])
        self.assertIn("emitted without title: 0, employer: 1, place: 0", err)

    def test_the_gate_asks_the_rules_on_the_exact_url_and_a_refusal_sends_nothing(self):
        mod = load(gated=True)
        asked = []
        for verdict, want in ((False, mod.EXIT_REFUSED), (None, mod.EXIT_UNKNOWN)):
            mod.robots_allowed = lambda host, path, agents: asked.append((host, path, agents)) or {"allowed": verdict, "reason": "r"}
            mod._gated = None               # any request would raise on it
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                mod.fetch("https://www.infopraca.pl/praca?pg=2")
            self.assertEqual(e.exception.code, want)
        self.assertEqual(asked, [("www.infopraca.pl", "/praca?pg=2", ("claude-user",))] * 2)


if __name__ == "__main__":
    unittest.main()
