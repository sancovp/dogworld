"""The plain gate over the store of facts: what is believed holds only where a fact warrants it."""
from __future__ import annotations

from dataclasses import dataclass

from .stats import Stats
from .world import World


@dataclass
class Verdict:
    passed: bool
    text: str            # what is told: what came of it, or the penalty
    reason: str          # what a program reads: "warranted" | "unwarranted" | "inconsistent:<...>"


def gate_perception(world: World, stats: Stats, warrant: str, abduced: str, *, told: str = "", penalty: str = "",
                    by: str = "", wisdom_cost: int = 1) -> Verdict:
    """Judge a belief resting on `warrant` and implying `abduced`: closed as a fact, or refused at a cost in WISDOM."""
    reason, why = "warranted", f"unwarranted({warrant})"
    if not world.warrants(warrant):
        reason = "unwarranted"
    else:
        closed, conflict = world.close(abduced, enablers=(warrant,), by=by)
        if not closed:
            reason, why = f"inconsistent:{conflict}", f"inconsistent({abduced})"
    if reason == "warranted":
        return Verdict(True, told, reason)
    return Verdict(False, f"{stats.delta('WISDOM', -wisdom_cost, reason=why)}: {penalty}", reason)
