#!/usr/bin/env python3
"""The closing date an English advert writes in its own text.

    d, written = closing("... to jobs@x.example by 23rd November 2026. Only shortlisted ...")

A date counts only behind words that are about applying: «not later than», «on or before», «closing date»,
«deadline», or a plain «by» that follows an address, «apply», «application» or «your CV» in the same
sentence. An advert can carry other dates: one read on 2026-12-10 asks for «Final proposal, with all
forms and CVs, ready for sign-off by 15th Dec 2026» and takes applications «to [address] by 9th Dec 2026». Several closing
dates in one text: the LATEST, so that an open advert is never hidden by the earlier one.
"""
import datetime
import re

MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
DATE = (r"(?:(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:of\s+|-)?([a-z]{3})[a-z]*\.?,?[\s-]*(\d{4})"
        r"|([a-z]{3})[a-z]*\.?\s+(\d{1,2})\s*(?:st|nd|rd|th)?,?\s+(\d{4})"
        r"|(\d{1,2})[/.](\d{1,2})[/.](\d{4}))")
_DATE = re.compile(DATE)
_DAYNAME = r"(?:(?:mon|tues|wednes|thurs|fri|satur|sun)day,?\s+(?:the\s+)?)?"
_BEHIND = re.compile(r"(?:(?:not|no) later than|on or before|(?:application )?deadline(?: is| date)?|closing date(?: is)?)\s*:?\s*(?:[ap]\.?m\.?\s+on\s+)?"
                     + _DAYNAME + DATE)
_BY = re.compile(r"\b(?:by|before)\s+(?:close of business\s+)?(?:on\s+)?" + _DAYNAME + DATE)
_APPLY = re.compile(r"@|\bappl(?:y|ication|ications)\b|\b(?:your|their|updated|detailed) (?:cv|resume)\b")


def _date(g):
    try:
        if g[0] and g[1] in MONTHS:
            return datetime.date(int(g[2]), MONTHS[g[1]], int(g[0]))
        if g[3] and g[3] in MONTHS:
            return datetime.date(int(g[5]), MONTHS[g[3]], int(g[4]))
        if g[6]:
            return datetime.date(int(g[8]), int(g[7]), int(g[6]))
    except ValueError:
        pass
    return None


def a_date(s):
    """The first real date written in `s`, or None."""
    return next((d for d in (_date(m.groups()) for m in _DATE.finditer((s or "").lower())) if d), None)


def closing(text):
    """(date, the words it is written in) of the latest closing date, or (None, None)."""
    low, found = re.sub(r"\s+", " ", text or ""), []
    flat, low = low, low.lower()
    for m in _BEHIND.finditer(low):
        found.append((_date(m.groups()[-9:]), flat[m.start():m.end()]))
    for m in _BY.finditer(low):
        # the sentence so far: a full stop inside an address is not the end of one
        before = re.split(r"\.\s", low[max(0, m.start() - 220):m.start()])[-1]
        if _APPLY.search(before):
            found.append((_date(m.groups()[-9:]), flat[m.start():m.end()]))
    found = [x for x in found if x[0]]
    return max(found, key=lambda x: x[0]) if found else (None, None)
