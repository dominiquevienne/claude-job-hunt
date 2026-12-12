#!/usr/bin/env python3
"""Is this advert still open on what it writes? One rule for every adapter (#2168, #2169).

**The case this exists for, 2026-12-10.** A sweep of the shipped adapters found some that KNEW an
advert was closed (they carried `expired: true`, or `state: closed`) and emitted it all the same,
and others that emitted adverts of 2024 whose page writes no closing date.

The rule:

- past its own closing date: closed, not emitted. **An advert that closes today is open.**
- no closing date, posted more than `max_age` days ago (60): not emitted, counted apart. Its
  openness is not established; it is not called closed.
- neither date: emitted, and counted, because nothing says it is old.

    o = Open(today_utc(), max_age=a.max_age)
    if not o.keep(r["closes"], r["posted"]):
        continue
    ...
    note(o.said())
"""
import datetime as _dt
import re

MAX_AGE = 60   # days; the pilot's ruling of 2026-12-10

_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


def day(v):
    """A `date` from a date, a datetime or a string that BEGINS with YYYY-MM-DD; else None."""
    if isinstance(v, _dt.datetime):
        return v.date()
    if isinstance(v, _dt.date):
        return v
    m = _DAY.match(str(v or ""))
    try:
        return _dt.date.fromisoformat(m.group(0)) if m else None
    except ValueError:
        return None


def today_utc():
    return _dt.datetime.now(_dt.timezone.utc).date()


class Open:
    """`today` has no default, so that a test always chooses it: `Open(today_utc())` in an adapter.
    `max_age` None or 0: no age limit."""

    def __init__(self, today, max_age=MAX_AGE):
        self.today = day(today)
        if self.today is None:
            raise ValueError(f"today: {today!r} is not a date")
        self.max_age = max_age or None
        self.closed = self.old = self.undated = self.kept = 0
        self.newest = None      # the latest posting date met, kept or not

    def keep(self, closes, posted=None, closed=False):
        """True when the advert is to be emitted. `closed=True`: the page itself says so, date or not."""
        until, since = day(closes), day(posted)
        if since and (self.newest is None or since > self.newest):
            self.newest = since
        if closed or (until and until < self.today):
            self.closed += 1
            return False
        if not until:
            if since and self.max_age and (self.today - since).days > self.max_age:
                self.old += 1
                return False
            if not since:
                self.undated += 1
        self.kept += 1
        return True

    def said(self):
        """What was set aside, for the run line; every count is printed, zero included."""
        s = f"set aside, not emitted: {self.closed} closed by the advert's own date or word, "
        s += (f"{self.old} with no closing date and posted more than {self.max_age} days ago (`--max-age`)" if self.max_age
              else "none for its age (no age limit on this run)")
        s += (f"; {self.undated} emitted with neither date" if self.undated else "") + "."
        # `checked_run.py` reads «0 open today»: adverts were read and none is open. Nothing read says nothing here.
        read = self.closed + self.old
        if read and not self.kept:
            s += f" 0 open today among the {read} read" + (f", the newest posted {self.newest}" if self.newest else "") + "."
        return s


# #2346: two more ways to say a zero, each with its witness. `checked_run.py` reads them; a zero without one stays a failure.
def kept_zero(read):
    """Adverts were READ and the search's own filters set every one aside. `read` must be at least 1."""
    return f"0 kept among the {read} read: the search's own filters set every one aside, a real zero."


def stated_zero(witness):
    """The board itself said that this search has no result; `witness` says how it said it."""
    return f"the board itself states 0 for this search ({witness}): a real zero, not a failure."


def add_max_age(parser):
    parser.add_argument("--max-age", type=int, default=MAX_AGE,
                        help=f"an advert with no closing date is emitted only up to this age in days (default {MAX_AGE}; 0: no limit)")
