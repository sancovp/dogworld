"""A library of routes that finds the one fit for a goal and runs it whole.

A route fits when what it needs from outside is held by the world now. One that runs to its end is ranked higher the next
time; one that goes unused fades, and can be dropped.

Needs `universal-chain-ontology`: `pip install "dogworld[circuits]"`.
"""
from __future__ import annotations

import re

from .sop import SOP
from .world import World

try:
    from .circuit import lift, Circuit, HAVE_UCO
except Exception:                       # pragma: no cover
    HAVE_UCO = False


class CircuitLibrary:
    """Routes ranked by how well they answer a search, then by what they made possible and how often they were used."""

    def __init__(self, sops: list[SOP] | None = None, *, w_fitness: float = 1.0) -> None:
        self.sops: list[SOP] = list(sops or [])
        self.w_fitness = w_fitness

    def add(self, sop: SOP) -> None:
        self.sops.append(sop)

    def score(self, sop: SOP) -> float:
        """What a route made possible, and how often it was used."""
        return self.w_fitness * sop.fitness + sop.run_count

    def retrieve(self, query: str) -> list[SOP]:
        """The routes that answer a search, the best first."""
        terms = [t for t in re.split(r"\W+", query.lower()) if t]
        scored = []
        for s in self.sops:
            hay = " ".join([s.name, s.subdomain, " ".join(s.tags),
                            " ".join(st.action for st in s.steps)]).lower()
            rel = sum(hay.count(t) for t in terms)
            if rel:
                scored.append((rel, self.score(s), s))
        scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
        return [s for _, _, s in scored]

    # ---- self-curation -------------------------------------------------------
    def decay(self, gamma: float = 0.8) -> None:
        """Let every route's use count for a little less."""
        for s in self.sops:
            s.run_count = int(s.run_count * gamma)

    def prune(self, min_score: float = 0.5) -> list[SOP]:
        """Drop the routes whose score has fallen below `min_score`, and return them."""
        keep, dropped = [], []
        for s in self.sops:
            (keep if self.score(s) >= min_score else dropped).append(s)
        self.sops = keep
        return dropped

    def top(self, k: int = 3) -> list[SOP]:
        """The routes with the highest score."""
        return sorted(self.sops, key=self.score, reverse=True)[:k]

    def conductable(self, query: str, world: World) -> "Circuit | None":
        """The best route for a search that can run in the world as it is now."""
        if not HAVE_UCO:
            raise RuntimeError("macro-actions need dogworld[circuits] (universal-chain-ontology)")
        for sop in self.retrieve(query):
            c = lift(sop)
            if all(world.warrants(t) for t in c.inputs):
                return c
        return None

    def run_macro(self, query: str, world: World):
        """Find a route for `query` that can run now, and run it. Returns it and how it ended, or two Nones when none can."""
        c = self.conductable(query, world)
        if c is None:
            return None, None
        res = c.conduct(world)
        from .circuit import LinkStatus
        if res.status == LinkStatus.SUCCESS and c.sop is not None:
            c.sop.run_count += 1            # one that runs to its end is ranked higher
        return c, res
