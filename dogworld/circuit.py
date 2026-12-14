"""A route as a chain that can be run: it stops at the first step the world does not warrant.

A circuit can stand as a step inside another. What it needs from outside, and what it gives, are worked out from its steps: it
needs every warrant none of them provides, and gives every fact none of them uses up.

Needs `universal-chain-ontology`: `pip install "dogworld[circuits]"`.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field

try:
    from uco import Link, Chain, LinkResult, LinkStatus
    HAVE_UCO = True
except Exception:                       # pragma: no cover
    HAVE_UCO = False
    Link = object                       # type: ignore

from .sop import SOP, Step, _slug
from .world import World


if HAVE_UCO:
    class GatedStep(Link):
        """A step that happens, and gives what it gives, only where the world warrants it."""

        def __init__(self, step: Step):
            self.step = step
            self.name = f"{step.agent}.{step.action}"

        async def execute(self, context=None, **kw):
            ctx = dict(context or {})
            world: World = ctx["world"]
            warrant, product = self.step.needs(ctx.get("places")), self.step.gives(ctx.get("places"))
            if warrant and not world.warrants(warrant):
                return LinkResult(status=LinkStatus.BLOCKED, context=ctx,
                                  error=f"junction not warranted: {warrant}")
            if product:                          # conducting the junction closes its product, if the world lets it
                closed, why = world.close(product, by=self.name, enablers=(warrant,) if warrant else ())
                if not closed:
                    return LinkResult(status=LinkStatus.BLOCKED, context=ctx, error=f"product refused: {why}")
            ctx.setdefault("conducted", []).append(self.name)
            return LinkResult(status=LinkStatus.SUCCESS, context=ctx)

        def describe(self, depth: int = 0) -> str:
            w = f"  ⟨{self.step.warrant}⟩" if self.step.warrant else ""
            return "  " * depth + f"{self.name}{w}"


def _terminals(steps: list[Step]) -> tuple[set[str], set[str]]:
    produced = {s.gives() for s in steps if s.produces}
    consumed = {s.needs() for s in steps if s.warrant}
    return consumed - produced, produced - consumed     # inputs, outputs


@dataclass
class Circuit:
    name: str
    chain: "Chain"
    inputs: set
    outputs: set
    sop: SOP | None = None
    steps: list = field(default_factory=list)   # every step, those of the circuits inside it included

    def conduct(self, world: World, places: "dict[str, str] | None" = None):
        """Run the circuit in a world, to its end or to the step it stops at.

        `places` carries it from the places it was learned in to others: `{"forest": "barn"}`.
        """
        return asyncio.run(self.chain.execute({"world": world, "places": places}))

    def conducts(self, world: World) -> bool:
        return self.conduct(world).status == LinkStatus.SUCCESS

    def describe(self) -> str:
        ins = ", ".join(sorted(self.inputs)) or "(none)"
        outs = ", ".join(sorted(self.outputs)) or "(none)"
        return f"Circuit '{self.name}'\n  IN  ⟶ {ins}\n  OUT ⟵ {outs}\n  " + self.chain.describe().replace("\n", "\n  ")


def lift(sop: SOP) -> Circuit:
    """Make a circuit of a route."""
    if not HAVE_UCO:
        raise RuntimeError("circuits need universal-chain-ontology: pip install dogworld[circuits]")
    chain = Chain(sop.slug, [GatedStep(s) for s in sop.steps])
    inputs, outputs = _terminals(sop.steps)
    return Circuit(sop.name, chain, inputs, outputs, sop, steps=list(sop.steps))


def compose(name: str, parts: list, *, sop: SOP | None = None) -> Circuit:
    """Make one circuit of several, each a circuit or a step, run in order."""
    if not HAVE_UCO:
        raise RuntimeError("circuits need universal-chain-ontology: pip install dogworld[circuits]")
    links, leaves = [], []
    for p in parts:
        if isinstance(p, Circuit):
            links.append(p.chain); leaves.extend(p.steps)
        elif isinstance(p, Step):
            links.append(GatedStep(p)); leaves.append(p)
        else:
            raise TypeError(f"compose parts must be Circuit or Step, got {type(p).__name__}")
    chain = Chain(_slug(name), links)
    inputs, outputs = _terminals(leaves)
    return Circuit(name, chain, inputs, outputs, sop, steps=leaves)


def _find_sub(seq: list, sub: list) -> "int | None":
    n, m = len(seq), len(sub)
    for i in range(n - m + 1):
        if seq[i:i + m] == sub:
            return i
    return None


def refactor_by_motif(sops: list[SOP], *, min_len: int = 2):
    """Make a circuit of the run of steps most shared between routes, and build each route that holds it on that circuit."""
    motifs = detect(sops, min_len=min_len)
    if not motifs:
        return None, [lift(s) for s in sops]
    motif = motifs[0]
    msig = [_same(s) for s in motif]
    sub = compose("sub:" + "-".join(s.action for s in motif), list(motif))
    rebuilt = []
    for sop in sops:
        seq = [_same(s) for s in sop.steps]
        i = _find_sub(seq, msig)
        if i is None:
            rebuilt.append(lift(sop))
        else:
            parts = list(sop.steps[:i]) + [sub] + list(sop.steps[i + len(motif):])
            rebuilt.append(compose(sop.name, parts, sop=sop))
    return sub, rebuilt


def _same(step: Step) -> tuple:
    """What makes two steps the same one: who does what, on which fact."""
    return (step.agent, step.action, step.needs())


def detect(sops: list[SOP], *, min_len: int = 2) -> list[list[Step]]:
    """The runs of steps that two or more routes share."""
    sig = _same
    counts: dict[tuple, int] = {}
    for sop in sops:
        seq, seen = [sig(s) for s in sop.steps], set()
        for L in range(min_len, len(seq) + 1):
            for i in range(len(seq) - L + 1):
                sub = tuple(seq[i:i + L])
                if sub not in seen:
                    counts[sub] = counts.get(sub, 0) + 1
                    seen.add(sub)
    by_sig = {sig(s): s for sop in sops for s in sop.steps}
    motifs = sorted((m for m, c in counts.items() if c >= 2), key=len, reverse=True)
    return [[by_sig[g] for g in m] for m in motifs]


def give_circuit(agent, circuit: Circuit) -> None:
    """Let an agent run a circuit by name."""
    if not hasattr(agent, "circuits"):
        agent.circuits = []
    agent.circuits.append(circuit)
