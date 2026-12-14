"""A route of steps that worked, kept so that it can be followed again.

Only the steps that a fact warranted are kept: a route is what held in the world, not everything that was tried. Before a route
is followed again each of its warrants is looked for, and the first that no longer holds is named. Routes are kept as JSON
files, and found again by the words in them.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

from .world import World


@dataclass
class FlowStep:
    """One step that was taken, and whether a fact warranted it."""
    agent: str
    action: str
    warrant: str = ""       # the fact the world had to hold; "" when it needs none
    produces: str = ""       # the fact this step closes (its output); "" = produces nothing
    place: str = ""
    passed: bool = True      # whether the world held its warrant


@dataclass
class Step:
    order: int
    agent: str
    action: str
    warrant: str = ""
    produces: str = ""       # the fact this step gives
    place: str = ""

    def needs(self, places: dict[str, str] | None = None) -> str:
        """The fact the world must hold for this step, in its own place or where `places` puts that place."""
        return self._there(self.warrant, places)

    def gives(self, places: dict[str, str] | None = None) -> str:
        """The fact this step closes, in its own place or where `places` puts that place."""
        return self._there(self.produces, places)

    def _there(self, fact: str, places: dict[str, str] | None) -> str:
        places = places or {}
        stated = fact.replace("{place}", self.place)
        return re.sub(r"\w+", lambda word: places.get(word.group(), word.group()), stated) if places else stated


@dataclass
class SOP:
    slug: str
    name: str
    domain: str
    subdomain: str = ""
    input_signature: dict = field(default_factory=dict)   # {param: {"example":.., "required":bool}}
    steps: list[Step] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    fitness: int = 0
    run_count: int = 0
    created_at: str = ""

    def to_json(self) -> dict:
        d = asdict(self)
        return d


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def extrude(name: str, domain: str, flow: list[FlowStep], *, subdomain: str = "",
            input_signature: dict | None = None, tags: tuple[str, ...] = (),
            fitness: int = 0, created_at: str = "") -> SOP:
    """Make a route of the warranted steps of what was done."""
    warranted = [s for s in flow if s.passed]
    steps = [Step(i + 1, s.agent, s.action, s.warrant, s.produces, s.place) for i, s in enumerate(warranted)]
    return SOP(slug=_slug(name), name=name, domain=domain, subdomain=subdomain,
               input_signature=input_signature or {}, steps=steps, tags=list(tags),
               fitness=fitness, created_at=created_at)


@dataclass
class Replay:
    ok: bool
    stale_at: int | None = None     # the first step whose warrant does not hold
    reason: str = ""


def replay(sop: SOP, world: World, *, place_of: dict[str, str] | None = None,
           places: dict[str, str] | None = None) -> Replay:
    """Look for each step's warrant in the world as it is now, and name the first that does not hold.

    `place_of` fills `{place}` in a warrant with where whoever follows the route is, and `places` carries the route from the places
    it was learned in to others.
    """
    place_of = place_of or {}
    for st in sop.steps:
        if not st.warrant:
            continue   # it needs no warrant
        fact = replace(st, place=st.place or place_of.get(st.agent, "")).needs(places)
        if not world.warrants(fact):
            return Replay(ok=False, stale_at=st.order, reason=f"warrant no longer holds: {fact}")
    return Replay(ok=True)


class SOPStore:
    """A folder of routes, one JSON file each, found again by the words in them."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)

    def save(self, sop: SOP) -> Path:
        d = self.root / sop.domain / (sop.subdomain or "")
        d.mkdir(parents=True, exist_ok=True)
        p = d / f"{sop.slug}.json"
        p.write_text(json.dumps(sop.to_json(), indent=2))
        return p

    def load_all(self) -> list[SOP]:
        out: list[SOP] = []
        for f in sorted(self.root.rglob("*.json")):
            raw = json.loads(f.read_text())
            raw["steps"] = [Step(**s) for s in raw.get("steps", [])]
            out.append(SOP(**raw))
        return out

    def search(self, query: str) -> list[SOP]:
        """The routes that hold the most of the words asked for, the most useful first."""
        terms = [t for t in re.split(r"\W+", query.lower()) if t]
        scored = []
        for sop in self.load_all():
            hay = " ".join([sop.name, sop.domain, sop.subdomain, " ".join(sop.tags),
                            " ".join(s.action for s in sop.steps)]).lower()
            score = sum(hay.count(t) for t in terms)
            if score:
                scored.append((score, sop.fitness, sop))
        scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
        return [s for _, _, s in scored]


@dataclass
class FlowRecorder:
    """Takes down steps as they happen. When one succeeds, the warranted steps since the last success become a route."""
    buffer: list[FlowStep] = field(default_factory=list)
    learned: list[SOP] = field(default_factory=list)

    def observe(self, step: FlowStep, *, success: bool = False, name: str = "", domain: str = "",
                **extrude_kw) -> "SOP | None":
        """Take down a step. When it succeeds, make a route of the warranted steps so far and begin again."""
        self.buffer.append(step)
        if not success:
            return None
        sop = extrude(name or "learned-route", domain or "General", list(self.buffer), **extrude_kw)
        self.buffer.clear()
        if sop.steps:                    # only learn a route that had at least one warranted step
            self.learned.append(sop)
            return sop
        return None


def promote_to_skill(sop: SOP, skills_dir) -> Path:
    """Write a route as a `SKILL.md`, the form in which coding agents are given skills."""
    d = Path(skills_dir) / sop.slug
    d.mkdir(parents=True, exist_ok=True)
    steps = "\n".join(f"{s.order}. {s.agent}: {s.action}" + (f"  (warrant: {s.warrant})" if s.warrant else "")
                      for s in sop.steps)
    desc = (f"A learned, gate-warranted route in {sop.domain}/{sop.subdomain}: "
            f"{', '.join(s.action for s in sop.steps)}.")
    md = (f"---\nname: {sop.slug}\ndescription: {desc}\n---\n\n"
          f"# {sop.name}\n\nLearned procedure (fitness {sop.fitness}; every step gate-warranted). "
          f"Inputs: {', '.join(sop.input_signature) or '(none)'}. Tags: {', '.join(sop.tags) or '(none)'}.\n\n"
          f"## Steps\n{steps}\n")
    p = d / "SKILL.md"
    p.write_text(md)
    return p
