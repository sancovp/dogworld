"""A circuit that no longer runs, mended.

Where it stops, a fact is missing. A step or a circuit that gives that fact, and can itself run now, is put in just before that
point, and the result is kept only if it then runs to its end. Everything is tried on a copy of the world first.

Needs `universal-chain-ontology`: `pip install "dogworld[circuits]"`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .circuit import Circuit, compose, HAVE_UCO
from .sop import Step
from .world import World

if HAVE_UCO:
    from uco import LinkStatus


@dataclass
class RepairResult:
    ok: bool
    circuit: Circuit | None = None
    note: str = ""


def _broken_warrant(result) -> "str | None":
    if result.status == LinkStatus.SUCCESS:
        return None
    m = re.search(r"junction not warranted:\s*(.+)$", (result.error or "").strip())
    return m.group(1).strip() if m else None


def _produces(part, fact: str) -> bool:
    return (fact in part.outputs) if isinstance(part, Circuit) else (part.gives() == fact)


def _precondition_holds(part, world: World) -> bool:
    if isinstance(part, Circuit):
        return all(world.warrants(t) for t in part.inputs)
    return (not part.warrant) or world.warrants(part.needs())


def repair(circuit: Circuit, world: World, producers: list) -> RepairResult:
    """Mend `circuit` for `world` with one of `producers`, the steps and circuits that can give it what it lacks."""
    if not HAVE_UCO:
        raise RuntimeError("repair needs dogworld[circuits] (universal-chain-ontology)")
    diag = circuit.conduct(world.copy())                 # diagnose without mutating the real world
    if diag.status == LinkStatus.SUCCESS:
        return RepairResult(True, circuit, "no repair needed — already conducts")
    W = _broken_warrant(diag)
    if W is None:
        return RepairResult(False, None, f"unrepairable: {diag.error}")
    prod = next((p for p in producers if _produces(p, W) and _precondition_holds(p, world)), None)
    if prod is None:
        return RepairResult(False, None, f"no conductable producer of {W!r} → escalate to the author")
    # splice the producer just before the broken junction
    steps = list(circuit.steps)
    idx = next((i for i, s in enumerate(steps)
                if s.needs() == W), len(steps))
    parts = steps[:idx] + [prod] + steps[idx:]
    repaired = compose(f"{circuit.name} (repaired)", parts, sop=circuit.sop)
    if repaired.conducts(world.copy()):     # tried on a copy, so a patch that fails leaves nothing in the world
        repaired.conduct(world)
        return RepairResult(True, repaired, f"spliced a producer of {W!r}; the patch conducts")
    return RepairResult(False, None, "the patch did not conduct — rejected")
