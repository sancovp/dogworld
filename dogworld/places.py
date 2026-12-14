"""Folders as places one moves between.

Each folder holds a `place.md` that says what can be done there and where one can go from it. Whoever is in the same place can
perceive each other and lend each other what they can do.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Place:
    name: str
    affords: list[str] = field(default_factory=list)   # what can be done here
    exits: list[str] = field(default_factory=list)      # where one can go from here
    desc: str = ""
    path: Path | None = None


def _parse_place(md: Path) -> Place:
    name, affords, exits, desc = md.parent.name, [], [], ""
    for ln in md.read_text().splitlines():
        s = ln.strip()
        low = s.lower()
        if low.startswith("affords:"):
            affords = [x.strip() for x in s.split(":", 1)[1].split(",") if x.strip()]
        elif low.startswith("exits:"):
            exits = [x.strip() for x in s.split(":", 1)[1].split(",") if x.strip()]
        elif s.startswith("# "):
            desc = s[2:].strip()
    return Place(name=name, affords=affords, exits=exits, desc=desc, path=md.parent)


class PlaceWorld:
    """The places found beneath a folder, and who is where."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.places: dict[str, Place] = {}
        for md in sorted(self.root.glob("*/place.md")):
            p = _parse_place(md)
            self.places[p.name] = p
        self.location: dict[str, str] = {}     # agent_name -> place_name
        self.shares: dict[str, list[str]] = {}  # agent -> what it lends whoever is in the same place

    def register_share(self, agent: str, skills: list[str]) -> None:
        """What an agent lets anyone in the same place do."""
        self.shares[agent] = list(skills)

    def shared_with(self, agent: str) -> dict[str, list[str]]:
        """What an agent can do here because others in the same place lend it."""
        place = self.location.get(agent)
        return {a: self.shares[a] for a in self.occupants(place, exclude=agent)
                if self.shares.get(a)}

    def spawn(self, agent: str, at: str) -> None:
        self.location[agent] = at

    def here(self, agent: str) -> Place:
        return self.places[self.location[agent]]

    def co_located(self, a: str, b: str) -> bool:
        return self.location.get(a) is not None and self.location.get(a) == self.location.get(b)

    def occupants(self, place: str, exclude: str = "") -> list[str]:
        return [a for a, p in self.location.items() if p == place and a != exclude]

    def move(self, agent: str, dest: str) -> tuple[bool, str]:
        here = self.here(agent)
        if dest not in here.exits:
            return False, f"no exit to {dest!r} from {here.name} (exits: {here.exits})"
        self.location[agent] = dest
        return True, f"{agent} moved to {dest}"

    def chart_for(self, agent: str) -> str:
        """What an agent is told of the place it is in."""
        p = self.here(agent)
        others = self.occupants(p.name, exclude=agent)
        lent = self.shared_with(agent)
        lent_str = "; ".join(f"{a} lends: {', '.join(sk)}" for a, sk in lent.items()) or "(none)"
        return (
            f"You are at: {p.name} ({p.desc}).\n"
            f"Here you can attempt: {', '.join(p.affords) or '(nothing)'}.\n"
            f"Skills lent to you by those nearby: {lent_str}.\n"
            f"Exits — you may move to: {', '.join(p.exits) or '(none)'}.\n"
            f"Others here with you: {', '.join(others) or '(no one)'}."
        )

    def capability(self, agent: str, intrinsic: list[str]) -> set[str]:
        """Everything an agent can do now: by itself, because of the place, and because of who is there."""
        cap = set(intrinsic) | set(self.here(agent).affords)
        for sk in self.shared_with(agent).values():
            cap |= set(sk)
        return cap
