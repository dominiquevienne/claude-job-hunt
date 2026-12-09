#!/usr/bin/env python3
"""A name in `withheld_fields` does not carry its CLASS — #1238, item 3.

    from _withheld import withheld_a_contact

    r = {..., "withheld_fields": noms}
    if withheld_a_contact(noms):
        r["contacts_withheld"] = True

**WHY THIS IS NOT A PREDICATE EACH ADAPTER CAN WRITE FOR ITSELF.** `withheld_fields`
answers "what did the document carry that this record does not", and that mixes two
unrelated things: something that **reaches a person** (an e-mail, a number, an address
to write to) and something dropped for a reason that has nothing to do with a contact
(a criterion #183 refuses to propagate, the vacancy's own latitude, a link nobody can
follow). `contacts_withheld` answers only the first. **Deriving it from the whole list
declares that a contact was withheld for a record where only the applicant's gender
was dropped** — which is #1007's defect, "declaring you withheld what nobody filed",
one class further along.

Three of the seven sites #1238 names mix the two classes, and one of them mixes them
*in a way no list can show*: `govtlc` puts `coordinates` in every record, because
every item carries Latitude/Longitude. **So a truthiness test on that list is True for
every record forever** — the derivation would look done and measure nothing.

WHAT WAS MEASURED, AND IT IS NOT A DENOMINATOR OF THREE

`#1238` opened on three Adecco Italy pages where `scrub` removed nothing while the
record said `True`. Item 1 closed that: of **N = 665** records emitted by the nine
boards whose bodies this repository holds, **K = 16** carried a redaction marker —
and on the **200** `acbar` records held with their provenance, the declaration is
`True` with an **empty** witness on **200 of 200**. That is the population, and it
is exact rather than a bound: `withheld_fields` is emitted on every one of them.

A LOCUS PREFIX IS NOT A CLASS

Five adapters namespace their witness — `description:e-mail`, `body:telephone`,
`company.phone`, `description.email`, `advertiser:phone`. The prefix records WHERE the
value sat in the document and the suffix records WHAT it was, so `classe()` judges the
suffix when the whole name is unknown. **Listing the prefixed spellings instead would
grow this vocabulary by one entry per adapter per field, forever**, and each entry
would have to be kept in step with a file nobody opens while editing this one.

THE DEFAULT CASE FAILS VISIBLY, ON PURPOSE

A name this module does not classify raises. The other two designs both lie: an
unknown name read as a contact **over**-declares (the #1236 lie), read as a
non-contact it **under**-declares — a contact removed and not said. Neither is safe,
so the sort has no default (`CLAUDE.md` §4: when a sort has a default case, choose the
one that fails visibly). The names are literals in our own source, never values off
the network, so the raise can only fire while a developer is adding one — and
`tests/test_core.py` asserts the vocabulary covers every name the carriers emit.
"""

# reaches a person
import re as _re

# #1609 (2026-12-07): the date guard of the scrubs, copied from `acbar.py`, kept any
# telephone candidate that CONTAINED a date shape -- `+996 551 90-93-93` and
# `0(701)-86-06-04` crossed it on Lalafo's real corpus. A candidate is spared only if it
# IS, whole, a valid date: day 1-31, month 1-12, a four-digit year 1900-2100.
# #1812 (2026-12-08): year first is also written with `/` and `.` («2026/12/08», the Taiwanese
# and Japanese form: 116 of 117 candidates on 1 000 Taiwanese titles were dates), and the ROC
# calendar writes a three-digit year first with `/` («115/12/08» = 2026-12-08), taken for
# years 100-150 (2011-2061) only.
_DATE_WHOLE = _re.compile(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})|(\d{1,2})[-/.](\d{1,2})[-/.](\d{2}|\d{4})"
                          r"|(\d{3})/(\d{1,2})/(\d{1,2})")


def is_date(s):
    """True only if `s`, stripped, is ENTIRELY one valid date -- or a RANGE of two, split
    by a spaced hyphen or a dash (`01.10.2026 - 31.10.2026` is one telephone candidate to
    the scrubs' expression) -- and never if it merely holds one."""
    s = (s or "").strip()
    parts = _RANGE.split(s)
    if len(parts) == 2:
        return all(_one_date(p) for p in parts)
    return _one_date(s)


_RANGE = _re.compile(r"\s+[-\u2013\u2014]\s+|\s*[\u2013\u2014]\s*")


def _one_date(s):
    m = _DATE_WHOLE.fullmatch(s.strip())
    if not m:
        return False
    if m.group(7):
        y, mo, d = int(m.group(7)), int(m.group(8)), int(m.group(9))
        return 1 <= d <= 31 and 1 <= mo <= 12 and 100 <= y <= 150
    if m.group(1):
        y, mo, d = m.group(1), int(m.group(2)), int(m.group(3))
    else:
        d, mo, y = int(m.group(4)), int(m.group(5)), m.group(6)
    return 1 <= d <= 31 and 1 <= mo <= 12 and (len(y) == 2 or 1900 <= int(y) <= 2100)


CONTACT = frozenset({
    "email",
    "telephone",
    "phone",
    "postal_address",
    "employer_email",
    "employer_phone",
    "application_email",
    "submission_email",
    # SYNONYMS, not finer classes. A witness names what ITS OWN adapter removed, so
    # this vocabulary records the names our source emits instead of imposing one —
    # `telephone`, `phone` and `employer_phone` already coexist here for that reason.
    # `mailto` is an address inside an href and `contact_email` one in prose: the FORM
    # differs, the class does not, and the description's own marker says which. Added
    # on 2026-11-11 for `jobsdz` and `dadlijobs`, after MEASURING that adding them
    # brings NO further file into the guard's derived scope and leaves no site
    # unguarded — 20 carriers and 28 sites before as after, on a bench armed by
    # emptying CONTACT, which collapses that scope to 0.
    "mailto",
    "contact_email",
    "contact_phone",
    # **A LOCUS PREFIX SAYS *WHERE* THE DATUM SAT; THE SUFFIX SAYS *WHAT* IT IS.** Five
    # adapters spell their witness `description:e-mail`, `body:telephone`,
    # `company.phone`, `description.email`, `advertiser:phone` — the same classes under
    # a namespace. `classe()` below strips the locus and judges the SUFFIX, which is the
    # line this file already takes for `mailto` against `contact_email`: the FORM
    # differs, the class does not. These five entries are the suffixes those spellings
    # leave behind; the prefixed spellings themselves are deliberately NOT listed, or
    # the vocabulary would grow by one entry per adapter per field forever.
    "e-mail",
    "messaging",
    "street",
    "address",
    "contactPhones",
    # **`ntchito`'s company handle, #1337.** A handle is a channel one can WRITE to,
    # which is `messaging` under its WP Job Manager name. Measured EMPTY on 100 of 100
    # records on 2026-11-26, so this classification is a JUDGEMENT on the field's form
    # and not a measurement of its content — declared as such, and inert today.
    "_company_twitter",
    # **A fax number, #1321 (`vieclam24h`'s `employer_info.fax`).** A line one can send a
    # document to is a channel that reaches someone. Measured on 2026-12-06 against the
    # derived scope of `ADeclarationOfContactsFollowsWhatTheRedactionActuallyTook`: 80
    # carriers and 89 sites before as after, on a bench armed by emptying CONTACT
    # (which collapses it to 0).
    "fax",
    # **A BLOCK THE SOURCE NAMES AS CONTACT DETAILS, whose members carry no name this file
    # reads — #1321, the private-key tranche.** `hh` and `tyomarkkinatori` drop every
    # top-level key named like a contact, on two APIs this project could not read on the
    # day (a 403 and a written refusal), so the members' shape is NOT measured. When a
    # filled member's path names a mail, a phone or a name, `dropped_blocks()` says which;
    # a filled member it cannot read is named here, under the source's own label: the
    # adapter dropped it AS a contact, and saying less would hide a removal.
    "contact_details",
})

# withheld for a reason that is NOT a contact
OTHER = frozenset({
    # criteria an advert states about a person and #183 refuses to propagate
    "gender",
    "nationality",
    "age",
    "age_range",
    # the vacancy's own geography, never a person's
    "coordinates",
    # a form, a careers page, or an address nobody can follow. When the link WAS a
    # way to reach someone — `mailto:`, `tel:`, a messaging host — the adapter says
    # so through `reached_a_person`, because this one name covers three causes and
    # only two of them are contacts.
    "application_link",
    # Suffixes left by a locus prefix, same rule as above. **A NAME IS NOT A CHANNEL**:
    # `advertiser:name` identifies, it does not reach, so it sits here beside `gender` —
    # withheld, and not a contact. `image` and `lastOnline` are a hiring manager's photo
    # and presence; `ghash`, `itemId` and `display` are the vacancy's own geohash and its
    # rendered address block, which is `coordinates` one notch further. **`display` was
    # first written `fullName` here, from a COMMENT that names the leaf rather than the
    # path `jobtoday.DROP` actually declares — `("addressInfo", "display")`. The raise
    # said so on the first run: a vocabulary read off prose instead of off the emitting
    # code is the `_travel` defect of #1316, one file further along.**
    "name",
    "display",
    "image",
    "lastOnline",
    "ghash",
    "itemId",
    # **WP Job Manager's meta keys as `ntchito` names them, #1337 — MEASURED on 100
    # records of `/wp-json/wp/v2/job-listings` on 2026-11-26, never classed on their
    # spelling.** `_company_website` was filled on 22 of 100 and all 22 were a company
    # URL: a site reaches no person. `_application` was filled on 46: **39 a URL and 7
    # an e-mail address** — ONE name, two causes, exactly `application_link`'s shape, so
    # it sits here and the adapter says through `reached_a_person` when the value it
    # withheld was an address. `_company_name` was EMPTY on 100 of 100: it is classed by
    # this file's own rule that A NAME IS NOT A CHANNEL, a judgement on its form.
    "_application",
    "_company_website",
    "_company_name",
    # **An identifier of the EMPLOYER in a public register** — `hellowork_jp` drops the
    # 法人番号 (corporate number) and the 事業所番号 (establishment number) with its contact
    # rows. A register number reaches nobody: withheld, and not a contact. #1321.
    "registration_number",
})


def classe(nom):
    """`"contact"`, `"other"` or `None` — the class of ONE name.

    The literal is tried first, so an adapter that spells a field exactly as this
    vocabulary does is judged on it. Only then is a LOCUS prefix stripped — the part
    before the last `.` or `:` — and the suffix judged instead.

    **Stripping can only ever REACH a verdict, never change one**: a name already in
    either set returns before the strip, so adding a prefixed spelling to the
    vocabulary tomorrow still wins over its suffix. And a suffix nobody classifies
    returns `None`, which `kinds` turns into the raise: the default case stays the one
    that fails visibly.
    """
    if nom in CONTACT:
        return "contact"
    if nom in OTHER:
        return "other"
    court = nom
    for sep in (".", ":"):
        court = court.rsplit(sep, 1)[-1]
    if court != nom:
        if court in CONTACT:
            return "contact"
        if court in OTHER:
            return "other"
    return None


def kinds(names):
    """`(contacts, others, unknown)`, each sorted and deduplicated."""
    seen = sorted(set(names or ()))
    par = {n: classe(n) for n in seen}
    return (
        tuple(n for n in seen if par[n] == "contact"),
        tuple(n for n in seen if par[n] == "other"),
        tuple(n for n in seen if par[n] is None),
    )


# **WHAT A `scrub` WROTE, READ BACK ON THE RECORD IT EMITTED — #1321.** The dominant
# `scrub` of this directory substitutes these markers and returns the text ALONE, so it
# cannot say what it took. Reading the markers on the emitted record is the one form that
# cannot diverge from it: a second detector would be a second judgement, and the two would
# drift. The names are suffixes `CONTACT` already holds.
MARKERS = (("e-mail", "[e-mail withheld]"),
           ("telephone", "[telephone withheld]"))


def taken(record, markers=MARKERS):
    """The contact names whose marker sits in any string of `record`, nested included.

    Returns a sorted list, empty when nothing was taken — an empty list, not `None`, so
    the caller decides how to emit the witness.
    """
    found = set()

    def walk(v):
        if isinstance(v, str):
            for nom, marque in markers:
                if marque in v:
                    found.add(nom)
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, (list, tuple)):
            for x in v:
                walk(x)

    walk(record)
    return sorted(found)


# **WHAT A `scrub` CANNOT MARK, READ ON THE SOURCE — #1321.** Eight adapters drop a
# STRUCTURED contact — a consultant object, a `ContactPoint`, an application address in its
# own field — that never reaches a text, so `taken()` cannot see it. For them the constant
# `contacts_withheld: True` was TRUE on most records; reading the markers alone would have
# silenced it, which is the silent direction. `present()` names the field when the SOURCE
# filled it, and stays silent when it did not, so the declaration follows the document.
_SENTINELS = frozenset({"undefined", "null", "none", "nan"})


def filled(v):
    """A POSITIVE floor: a value is filled only if it passes, never because it misses a list.

    A string needs a letter or a digit, and is refused when it is a flight-data reference
    (`$undefined`, `$3e`) or a literal sentinel; a number or a `True` counts; a container
    counts when one of its members does.
    """
    if v is None or v is False:
        return False
    if isinstance(v, str):
        t = v.strip()
        return (any(c.isalnum() for c in t) and not t.startswith("$")
                and t.lower() not in _SENTINELS)
    if isinstance(v, (int, float)):
        return True
    if isinstance(v, dict):
        return any(filled(x) for x in v.values())
    if isinstance(v, (list, tuple)):
        return any(filled(x) for x in v)
    return False


_MAIL_KEY = r"mail"
_PHONE_KEY = r"phone|puhelin|\btel\b|mobile|gsm|fax"
_NAME_KEY = r"name|nimi|person|henkil"


def dropped_blocks(source, keys):
    """Witness names for the top-level `keys` an adapter drops BY THEIR NAME, read on `source`.

    A key whose value is not `filled()` names nothing: it was empty in the document. Inside
    a filled one, every filled leaf (a boolean is a flag, never a datum) is classed by the
    INNERMOST key of its path that names a mail, a phone or a name, and becomes
    `<key>:e-mail`, `<key>:telephone` or `<key>:name`; a leaf no key of its path names
    becomes `<key>:contact_details`. Returns a sorted list.
    """
    import re
    out = set()
    for k in keys:
        v = source.get(k) if isinstance(source, dict) else None
        if not filled(v):
            continue

        def walk(x, path):
            if isinstance(x, dict):
                for kk, vv in x.items():
                    walk(vv, path + (str(kk),))
            elif isinstance(x, (list, tuple)):
                for vv in x:
                    walk(vv, path)
            elif not isinstance(x, bool) and filled(x):
                for cle in reversed(path):
                    for motif, nom in ((_MAIL_KEY, "e-mail"), (_PHONE_KEY, "telephone"), (_NAME_KEY, "name")):
                        if re.search(motif, cle, re.I):
                            out.add(f"{k}:{nom}")
                            return
                out.add(f"{k}:contact_details")

        walk(v, (str(k),))
    return sorted(out)


def present(source, spec):
    """The names of `spec` — `{witness name: [path, ...]}` — whose value `source` filled.

    A path is a tuple of keys; a list met on the way is walked member by member, so
    `("Locations", "Address", "Line1")` reaches every location. Returns a sorted list.
    """
    def reach(v, path):
        if not path:
            return filled(v)
        if isinstance(v, (list, tuple)):
            return any(reach(x, path) for x in v)
        if isinstance(v, dict):
            return reach(v.get(path[0]), path[1:])
        return False

    return sorted(n for n, paths in spec.items() if any(reach(source, tuple(p)) for p in paths))


def lines(texts, mail_re, phone_re, date_re=None, locus="contact"):
    """The witness names for a contact BLOCK the adapter never emits — one per line it held.

    A block (`job-ad-contact`, `contactInfo`) sits in the page, apart from any text the
    record carries, so `taken()` cannot see it. Each filled line is judged by the adapter's
    OWN expressions — the ones its `scrub` uses — so the two cannot drift: an address is
    `<locus>:e-mail`, a telephone `<locus>:telephone` (a date is not one), anything else
    `<locus>:name`, which identifies and does not reach. Returns a set.
    """
    found = set()
    for t in texts or ():
        t = (t or "").strip()
        if not filled(t):
            continue
        if mail_re.search(t):
            found.add(locus + ":e-mail")
        elif phone_re.search(t) and not (date_re and date_re.search(t)):
            found.add(locus + ":telephone")
        else:
            found.add(locus + ":name")
    return found


def withheld_a_contact(names, reached_a_person=False):
    """Did something that reaches a person leave this record?

    `reached_a_person` is for the case a name cannot express: `wazefnisy` drops an
    `application_link` either because it opens a conversation with someone or because
    it is not an address at all, and it names both the same way.
    """
    contacts, _others, unknown = kinds(names)
    if unknown:
        raise ValueError(
            "withheld_fields names %s, which _withheld classifies neither as a "
            "contact nor as anything else. Classify it here rather than letting "
            "`contacts_withheld` guess: read as a contact the record over-declares, "
            "read as anything else it hides a removal." % (", ".join(unknown),))
    return bool(contacts) or bool(reached_a_person)


# ---------------------------------------------------------------------------------------
# THE BOUNDS OF A PHONE NUMBER IN FREE TEXT — one definition for every adapter. #1812.
#
# 103 adapters carried their own `(?<![\w/…])<body>(?!\w)`. **In Python 3 `\w` is Unicode**:
# a CJK character, an Arabic, Persian, Cyrillic or Thai letter all count as `\w`, so a number
# written against one — «聯絡人王先生0912345678», «هاتف0912345678», «тел0912345678», or
# «0912345678聯絡» — failed the bound and WENT OUT UNSCRUBBED. Measured by `ab` on 2026-12-08
# building `taiwanjobs.py` (#1810): a recruiter's number glued to a supervisor's name.
#
# - LEFT: no ASCII letter, no underscore, no digit of any script before the number. An ASCII
#   letter still protects a reference code («REF12345678»); a letter of any other script no
#   longer shields a number. `/` is gone from the bound: «Tel/0912 345 678» is a number. The
#   cost, stated: an id ending a URL path in free text is withheld too — a lost id, never a
#   leaked number. `not_after` keeps an adapter's own guard against a price («$», «€», «£»).
# - RIGHT: the same class, for the same reason.
# - A DATE IS NOT DECIDED HERE. The pattern finds candidates; `is_date` above spares one that
#   IS a date or a range of two (#1609). A guard inside the pattern would cut
#   «01.10.2026 - 31.10.2026» in two and withhold the second half.
# - EACH ADAPTER KEEPS ITS OWN BODY — which separators, how many digits — tuned per country,
#   with the reasons in the comments beside each call.
PHONE_LEFT_CLASS = r"A-Za-z_\d"


# `not_after` is a PRICE guard and nothing else (#1812 follow-up, 2026-12-08). Every other
# character in the left bound re-opens the leak: `not_after="/.-"` let «王先生-0912345678»,
# «Tel.0912345678» and «Tel/0912345678» through, measured on the four adapters of #1820
# before they merged. A currency sign is the only thing that legitimately sits glued to a
# long run of digits that is not a number someone dials.
CURRENCY = frozenset("$€£¥₩₹₽₺₦₵₱฿₫₪₸₴₲₡₭₮﷼")


# #1829 (2026-12-08): a SHORT number after a phone cue. The adapters' bodies require 7 to 9
# digits; a number of 4 to 7 digits leaked whenever its country's plan has one (the
# Maldives: «Driver (call 7771234)», measured by ab). Lowering every body to 4 digits would eat
# years, salaries and room numbers, so a short number is withheld ONLY when a phone cue
# stands right before it — «Tel: 2345», «電話：2345678», «هاتف 123456». The cue is not
# consumed (look-behind), only the number is. Applied by `phone()` itself, so every call
# site carries it without being edited. A bare 7-digit number with no cue is the business of
# the adapters whose country writes one: their body goes to `{5,}` (see the corpus test).
#
# Each language lists the countries whose ITU national numbering plan was READ to establish
# that it has numbers shorter than the bodies' minimum (document id T0202…, posted date, on
# www.itu.int/oth/T0202): the lengths are in #1829. A cue word is what a person writes before
# a number in that language; it is not a length, and it is not guessed from the plan.
PHONE_CUES = (
    ("English", ("tel", "tel no", "telephone", "phone", "ph", "mobile", "mob", "cell", "call",
                 "whatsapp", "hotline", "contact"),
     "GB T02020000DD0004 2025-02-28, IE T02020000680001 2018-09-10, KE T02020000700008 2020-11-30, "
     "GY T020200005D0020 2026-11-12, BN T020200001F0002 2014-07-28, MU T02020000880015 2025-11-28, "
     "FK T02020000460002 2020-07-28, BT T02020000190005 2025-10-09, LK T02020000C30001 2009-09-28, "
     "PG T02020000A40011 2026-08-31, "
     "NZ T02020000990003 2025-11-18, "
     "NANP: AG T02020000080001 2007-02-12, BB T02020000130003 2022-03-25, BM T02020000180004 "
     "2024-03-14, BS T02020000100003 2017-10-13, JM T020200006C0002 2019-07-17, KY T02020000270015 "
     "2026-02-26, LC T02020000B10002 2014-04-24, TT T02020000D40015 2023-02-14, VC "
     "T02020000B30003 2022-08-12, PR T02020000AA0001 2006-07-20, ER T02020000420001 2009-03-30"),
    ("Spanish", ("tel", "teléfono", "telefono", "tlf", "cel", "celular", "móvil", "movil",
                 "llamar", "llame", "whatsapp", "wsp"),
     "AR T02020000090001 2011-12-16, BO T020200001A0001 2006-07-20, CO T020200002C0002 2020-01-27, "
     "DO T020200003C0001 2010-06-04, EC T020200003D0001 2012-09-20, MX T020200008A0004 2024-08-30, "
     "PE T02020000A60001 2010-09-07, PY T02020000A50002 2021-10-07, UY T02020000E00001 2014-02-20, "
     "VE T02020000E30002 2025-06-30, PA (ITU links the regulator), PR T02020000AA0001 2006-07-20"),
    ("Portuguese", ("telefone", "telemóvel", "telemovel", "tel", "contacto", "ligar"),
     "CV T02020000260002 2022-01-11, TL T02020000D00002 2013-04-23"),
    ("French", ("tél", "tel", "téléphone", "telephone", "portable", "gsm", "appelez", "contact"),
     "LU T020200007D0002 2021-05-31, CD T02020000370001 2013-02-26"),
    ("Dutch / Papiamento", ("tel", "telefoon", "bel", "mob"),
     "AW T020200000B0001 2011-04-18, SR T02020000C50006 2026-07-14"),
    ("Arabic", ("هاتف", "الهاتف", "تلفون", "جوال", "الجوال", "موبايل", "اتصال", "للتواصل", "واتساب",
                "رقم الهاتف"),
     "SY T02020000C90005 2026-07-30, YE T02020000E70004 2026-10-29, ER T02020000420001 2009-03-30"),
    ("Tigrinya", ("ቴሌፎን", "ስልኪ"), "ER T02020000420001 2009-03-30"),
    ("Persian / Dari / Pashto", ("تلفن", "تلفون", "تیلفون", "شماره تماس", "تماس", "موبایل", "همراه",
                                 "واتساپ"),
     "IR T02020000660035 2026-10-01, AF T02020000010003 2017-03-30"),
    ("Burmese", ("ဖုန်း", "ဆက်သွယ်ရန်"), "MM T02020000920024 2025-05-14"),
    ("Lao", ("ໂທ", "ເບີໂທ"), "LA T02020000750001 2011-02-15"),
    ("Kyrgyz / Kazakh / Russian", ("тел", "телефон", "моб", "байланыш", "байланыс", "звоните"),
     "KG T02020000740008 2025-08-20, KZ T020200006F0003 2026-05-04"),
    ("Mongolian", ("утас", "холбоо барих"), "MN T020200008E0008 2026-03-12"),
    ("Hungarian", ("tel", "telefon", "mobil"), "HU T02020000610006 2026-04-30"),
    ("Slovak / Slovene / Croatian / Bosnian", ("tel", "telefon", "mob", "mobitel", "kontakt"),
     "SK T02020000BD0003 2023-07-11, SI T02020000BE0002 2018-09-10, HR T02020000320003 2016-05-13, "
     "BA T020200001B0001 2017-05-15"),
    ("Icelandic", ("sími", "simi"), "IS (ITU links the regulator)"),
    ("Sinhala / Tamil", ("දුරකථන", "தொலைபேசி"), "LK T02020000C30001 2009-09-28"),
    ("Swahili", ("simu", "piga"), "KE T02020000700008 2020-11-30"),
    ("Somali", ("tel", "telefoon", "wac"), "SO T02020000C00005 2025-01-31"),
)
PHONE_CUE_SEPARATORS = ("", " ", ":", ": ", " :", " : ", ".", ". ", ".:", ".: ", "：", "： ", "-",
                        " - ", "/", " / ", "#", " #", "# ", " #:", "(", " (", " no ", " no. ",
                        " nº ", " n° ")


def _cued():
    """Look-behinds grouped by width (Python wants each one fixed-width; same-width
    alternatives are allowed), case-insensitive; then 4 to 7 digits, counted, that end there."""
    by = {}
    for _, words, _ in PHONE_CUES:
        for w in words:
            for sep in PHONE_CUE_SEPARATORS:
                by.setdefault(len(w + sep), set()).add(_re.escape(w + sep))
    behind = "|".join("(?<=" + "|".join(sorted(v)) + ")" for _, v in sorted(by.items()))
    # a bare year (1900–2099) after «call» or «contact» is a year, not a number
    return (r"(?=[+(\d])(?i:" + behind + r")(?!(?:19|20)\d\d(?![\s().\-]?\d))"
            r"\+?\(?\d(?:[\s().\-]?\d){3,6}"
            r"(?![A-Za-z_\d])(?![\s().\-]?\d)")


PHONE_CUED = _cued()


# #1829: a 7-digit number counted in DIGITS — at most one separator between two digits. The
# bodies count characters (`\d[\d\s().\-]{6,}\d`), so lowering their minimum lets a salary
# range through as well: «$500-600 Monthly» became «$[telephone withheld]» (jobcentrebrunei,
# caught by its own test). Seven digits, counted, keep «500-600» and take «234-5678».
# Neither end may continue the number through a separator: «20.000-25.000 lei» is not
# «20.000-25» (measured on the Latin corpus, 3 titles).
PHONE_SEVEN = r"(?<!\d)(?<!\d[\s.\-])\d(?:[\s.\-]?\d){6}(?![\s().\-]?\d)"


# #1831 (2026-12-09): a RANGE is not a number someone dials. The bodies count characters, so a
# range of two years («Surgery Registrars - 2027-2028», jobs.govt.nz; «Année 2026-2027», 5 of
# 9 554 Latin titles) or of two amounts with thousands separators («20.000-25.000 lei», 2 of
# the same 9 554) was withheld whole. Most adapters withhold with no spare callback (89 of
# 115 calls), so the guard is in the expression: a candidate may not START on a whole range,
# nor inside an amount's own digits when a range follows. Whole means nothing continues it:
# «Registrars 2027-2028 04 385 5999» is one run and stays withheld.
# - Years: 19xx/20xx, a dash, the second 0 to 5 after the first (ab's local guard of #1839,
#   moved here) — «2027-1028», «2027-2099», «2020-2026» and «2027 2099» stay withheld.
# - Amounts: 1 to 3 digits then groups of exactly 3 after «.» or «,» (and cents), on BOTH
#   sides. A space is not a thousands separator here: telephones are grouped by spaces.
_YEAR_RANGES = "|".join(f"{y}\\s*[-\u2013\u2014]\\s*(?:{'|'.join(str(y + k) for k in range(6) if y + k <= 2099)})"
                        for y in range(1900, 2100))
_AMOUNT = r"\d{1,3}(?:[.,]\d{3})+(?:[.,]\d{1,2})?"
_RANGE_ENDS = r"(?![\s().\-]?\d)(?![.,]\d)"
PHONE_NOT_A_RANGE = (r"(?!(?:" + _YEAR_RANGES + r"|" + _AMOUNT + r"\s*[-\u2013\u2014]\s*" + _AMOUNT + r")" + _RANGE_ENDS + r")"
                     r"(?!(?<=\d[.,])[\d.,]*\s*[-\u2013\u2014]\s*" + _AMOUNT + _RANGE_ENDS + r")")


# The North American Numbering Plan's own shapes (#1870): ten digits written 3-3-4, with an
# optional `+1`/`1` and brackets around the area code, or the seven-digit local 3-4. Nothing
# else is an NANP telephone: a numbered company («9479-7438 Québec inc», «1234567 Canada inc»),
# a job code («CNP 70010 - 5989») or a reference («ACVSAD-20261008») fits none of these shapes.
# Measured on Québec emploi (2026-12-09): the character-counting body withheld 204 fields of
# 4 966 adverts, none a telephone; this body withheld 0 of them and catches every form below.
NANP = r"(?:(?:\+?1[\s.\-]?)?(?:\(\d{3}\)\s?|\d{3}[\s.\-]?)\d{3}[\s.\-]?\d{4}|\d{3}[\s.\-]\d{4})"
# Its members, as ISO 3166 codes (NANPA's list of participating countries and territories).
NANP_COUNTRIES = frozenset({"US", "CA", "AG", "AI", "AS", "BB", "BM", "BS", "DM", "DO", "GD", "GU", "JM", "KN",
                            "KY", "LC", "MP", "MS", "PR", "SX", "TC", "TT", "VC", "VG", "VI"})


def phone(body, not_after="", seven=False):
    """The adapter's own `body` between the shared ASCII bounds. `not_after`: currency signs
    that may not precede the number (an adapter's price guard) — anything else is refused.
    `seven=True`: the adapter's country writes 7-digit numbers (its ITU plan, #1829) — a bare
    7-digit number is withheld too."""
    other = sorted(set(not_after) - CURRENCY)
    if other:
        raise ValueError(f"not_after={not_after!r}: {other} are not currency signs. A character "
                         f"in the left bound lets a number written after it go out unscrubbed "
                         f"(#1812); only a price guard belongs here.")
    extra = "".join(not_after)
    if seven:
        body = r"(?:" + body + r"|" + PHONE_SEVEN + r")"
    return _re.compile(r"(?:(?<![" + PHONE_LEFT_CLASS + extra + r"])" + PHONE_NOT_A_RANGE + body + r"(?![A-Za-z_\d]))"
                       r"|(?:" + PHONE_CUED + r")")
