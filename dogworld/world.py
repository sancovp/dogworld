"""The store of facts the rest of these parts stand on: it refuses a contradiction.

A fact is a string, `near(dog,owl)` or `heard(dog,owl)@3`, and its denial begins with `!`. A fact is refused when its denial
is held, or when its predicate was declared functional and another value is held for the same subject: a dog at the barn is
not at the field. Nothing else is inferred. Facts live in memory, and can be kept in a sqlite file.
"""
from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass, field

_PRED_RE = re.compile(r"^(?P<neg>!?)(?P<pred>[A-Za-z_][\w]*)(?:\((?P<args>.*)\))?(?P<tail>@\w+)?$")


@dataclass(frozen=True)
class Fact:
    raw: str
    neg: bool
    pred: str
    args: tuple[str, ...]
    tail: str  # e.g. "@3" tick suffix, kept as part of identity

    @staticmethod
    def parse(s: str) -> "Fact":
        s = s.strip()
        m = _PRED_RE.match(s)
        if not m:
            raise ValueError(f"unparseable fact: {s!r}")
        args_s = m.group("args")
        args = tuple(a.strip() for a in args_s.split(",")) if args_s else ()
        return Fact(raw=s, neg=bool(m.group("neg")), pred=m.group("pred"),
                    args=args, tail=m.group("tail") or "")

    @property
    def positive(self) -> str:
        """The raw fact without its leading negation."""
        return self.raw[1:] if self.neg else self.raw


class World:
    def __init__(self) -> None:
        self.facts: set[str] = set()
        self.events: list[str] = []
        # functional[pred] = k: the first k arguments are the subject, which has one value for the rest
        self._functional: dict[str, int] = {}
        # which fact made which other possible
        self.enables: dict[str, set[str]] = {}      # f -> {g : f enabled g} 
        self.enabler_of: dict[str, set[str]] = {}   # g -> {f : f enabled g}
        self.food: set[str] = set()                 # facts that needed no other
        self.closed_by: dict[str, str] = {}         # fact -> who brought it about

    # ---- schema ----------------------------------------------------------------
    def declare_functional(self, pred: str, subject_arity: int = 1) -> None:
        """Declare `pred` functional: one value-tuple per subject (the first `subject_arity` args)."""
        self._functional[pred] = subject_arity

    # ---- what contradicts what ---------------------------------------------------
    def consistent_with(self, fact: str) -> tuple[bool, str]:
        """Whether a fact can be held beside what is held, and why not."""
        f = Fact.parse(fact)
        # 1. negation conflict
        if f.neg:
            if f.positive in self.facts:
                return False, f"negation conflict: {f.positive!r} is already closed"
        else:
            if ("!" + f.raw) in self.facts:
                return False, f"negation conflict: {'!' + f.raw!r} is already closed"
        # 2. functional conflict
        k = self._functional.get(f.pred)
        if k is not None and not f.neg:
            subj = f.args[:k]
            for other in self.facts:
                of = Fact.parse(other)
                if of.neg or of.pred != f.pred or of.tail != f.tail:
                    continue
                if of.args[:k] == subj and of.args != f.args:
                    return False, (f"functional conflict on {f.pred}({','.join(subj)}): "
                                   f"{other!r} already closed, cannot also close {fact!r}")
        return True, "ok"

    # ---- holding a fact ----------------------------------------------------------
    def close(self, fact: str, *, note: str = "", enablers: tuple[str, ...] = (),
              food: bool = False, by: str = "") -> tuple[bool, str]:
        """Hold a fact, if nothing held contradicts it. Returns whether it is held, and why not.

        `enablers` are the facts that made this one possible, `food` marks one that needed none, and `by` is who brought it about.
        """
        ok, reason = self.consistent_with(fact)
        if not ok:
            self.events.append(f"REJECT close({fact}) :: {reason}")
            return False, reason
        if fact not in self.facts:
            self.facts.add(fact)
            self.events.append(f"close({fact})" + (f" :: {note}" if note else ""))
            if food:
                self.food.add(fact)
            if by:
                self.closed_by[fact] = by
            for e in enablers:
                self.enables.setdefault(e, set()).add(fact)
                self.enabler_of.setdefault(fact, set()).add(e)
        return True, "ok"

    def warrants(self, fact: str) -> bool:
        """Whether this very fact is held."""
        return fact in self.facts

    def copy(self) -> "World":
        """A copy to try things on, what made what possible along with it."""
        w = World()
        w.facts = set(self.facts)
        w.events = list(self.events)
        w._functional = dict(self._functional)
        w.enables = {k: set(v) for k, v in self.enables.items()}
        w.enabler_of = {k: set(v) for k, v in self.enabler_of.items()}
        w.food = set(self.food)
        w.closed_by = dict(self.closed_by)
        return w

    def log(self, msg: str) -> None:
        self.events.append(msg)

    def dump(self) -> str:
        facts = ", ".join(sorted(self.facts)) or "(none)"
        return f"WORLD facts: {facts}\n  trace:\n    " + "\n    ".join(self.events)

    # ---- optional local sqlite snapshot (persistence; local file only) ----------------
    def snapshot_sqlite(self, path: str) -> None:
        con = sqlite3.connect(path)
        con.execute("CREATE TABLE IF NOT EXISTS facts(fact TEXT PRIMARY KEY)")
        con.execute("CREATE TABLE IF NOT EXISTS events(i INTEGER PRIMARY KEY, msg TEXT)")
        con.execute("DELETE FROM facts"); con.execute("DELETE FROM events")
        con.executemany("INSERT OR IGNORE INTO facts VALUES(?)", [(f,) for f in sorted(self.facts)])
        con.executemany("INSERT INTO events(msg) VALUES(?)", [(e,) for e in self.events])
        con.commit(); con.close()
