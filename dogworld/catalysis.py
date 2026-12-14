"""What each fact made possible, counted.

A fact is worth what followed from it: `cat` counts the facts it led to, however far on, and `fitness` adds that up for whoever
brought each about. `max_raf` finds, among things that can happen, every one that can be reached from a given start. It is named for
the autocatalytic sets of Hordijk and Steel, and leaves their catalysts out: it asks only whether what each one needs is there.
"""
from __future__ import annotations

from dataclasses import dataclass

from .world import Fact, World


# ── what did follow ──────────────────────────────────────────────────────
def descendants(world: World, f: str) -> set[str]:
    """Every fact that one led to, however far on."""
    seen: set[str] = set()
    stack = list(world.enables.get(f, ()))
    while stack:
        g = stack.pop()
        if g in seen:
            continue
        seen.add(g)
        stack.extend(world.enables.get(g, ()))
    return seen


def cat(world: World, f: str) -> int:
    """How many facts this one led to. One that nothing followed from counts for nothing."""
    return len(descendants(world, f))


@dataclass
class Fitness:
    by_agent: dict[str, int]
    by_fact: dict[str, int]

    def top(self) -> str:
        return max(self.by_agent, key=self.by_agent.get) if self.by_agent else "(none)"


def fitness(world: World) -> Fitness:
    """For each agent, what the facts it brought about led to."""
    by_fact = {f: cat(world, f) for f in world.facts}
    by_agent: dict[str, int] = {}
    for f, agent_method in world.closed_by.items():
        agent = agent_method.split(".")[0]
        by_agent[agent] = by_agent.get(agent, 0) + by_fact.get(f, 0)
    return Fitness(by_agent=by_agent, by_fact=by_fact)


# ── what could follow ────────────────────────────────────────────────────
@dataclass(frozen=True)
class Reaction:
    """Something that can happen when `requires` holds, and that gives `produces`."""
    name: str
    requires: str   # predicate (args stripped)
    produces: str   # predicate


def _pred(template: str) -> str:
    """The predicate of a fact, without its arguments and its moment."""
    base = template.split("(")[0].split("@")[0].strip()
    return base


def max_raf(reactions: list[Reaction], food: set[str]) -> list[Reaction]:
    """The largest set of reactions that can be reached from `food`.

    Each reaction in it has what it requires from `food` or from another in the set. It is empty when nothing can begin.
    """
    food_preds = {_pred(f) for f in food}
    available = set(food_preds)
    raf: list[Reaction] = []
    changed = True
    while changed:
        changed = False
        for r in reactions:
            if r in raf:
                continue
            if r.requires in available:        # it can happen
                raf.append(r)
                if r.produces not in available:
                    available.add(r.produces)
                changed = True
    return raf
