"""What runs in the box: it wakes a world from its ontology, lets it live its turns, and says what happens.

Everything a world is and does is in the ontology it is given. This gives it only what no ontology can hold: a way to
ask the other side, and a limit on how long its code may run.
"""
from __future__ import annotations

import json
import os
import signal
import sys
import traceback
from typing import Any, Callable, Dict

from owl22python import Ontology, add_class, build_classes, class_names, read_class, read_object

from .box import plain
from .spawning import SEED

LIMIT = 10.0  # seconds the code of one event may work, unless the world is given another limit


class Refused(Exception):
    """An event that rested on something false."""


class Silent(Exception):
    """A question the LLM gave no answer to."""


class Hands:
    """What a world reaches outside itself with."""

    Refused, Silent, plain = Refused, Silent, staticmethod(plain)
    limit = LIMIT

    def __init__(self):
        # The pipes are kept apart from the standard ones, so that nothing a world prints is taken for a message.
        self._from = os.fdopen(os.dup(0), "r", encoding="utf-8")
        self._to = os.fdopen(os.dup(1), "w", encoding="utf-8")
        os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
        os.dup2(2, 1)

    def hear(self) -> Dict[str, Any]:
        line = self._from.readline()
        if not line:
            raise SystemExit("the other side is gone")
        return json.loads(line)

    def tell(self, said: Dict[str, Any]) -> None:
        self._to.write(json.dumps(said, default=str) + "\n")
        self._to.flush()

    def ask(self, question: str) -> str:
        try:
            return self._asked({"ask": str(question)})
        except PermissionError as error:
            raise Silent(str(error)) from None

    def fetch(self, address: str) -> str:
        return self._asked({"fetch": str(address)})

    def _asked(self, said: Dict[str, Any]) -> str:
        """Ask, with the time the answer takes not counted against the code that asks."""
        left = signal.setitimer(signal.ITIMER_REAL, 0)[0]
        try:
            self.tell(said)
            heard = self.hear()
        finally:
            signal.setitimer(signal.ITIMER_REAL, left)
        if "refused" in heard:
            raise PermissionError(heard["refused"])
        return heard["answer"]

    def careful(self, act: Callable[[], Any]) -> Any:
        """Run a world's own code, and stop it when it does not end."""
        def stop(*_: Any) -> None:
            raise TimeoutError(f"the code ran for more than {self.limit:g} seconds without ending")

        signal.signal(signal.SIGALRM, stop)
        signal.setitimer(signal.ITIMER_REAL, self.limit)
        try:
            return act()
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)


class Life:
    """A world living: woken anew for each turn, so that one that has changed its own class lives on as the new one."""

    def __init__(self, start: Dict[str, Any], hands: Hands):
        self.hands, self.ontology = hands, Ontology.from_xml(start["ontology"])
        self.sound = self._own_classes(Ontology.from_xml(SEED.read_text(encoding="utf-8")))
        hands.limit = start.get("limit", LIMIT)

    def _own_classes(self, ontology: Ontology) -> Dict[str, Any]:
        """The classes the seed states, as an ontology states them now."""
        seeded = getattr(self, "sound", None) or class_names(ontology)
        return {name: read_class(ontology, name) for name in seeded}

    def step(self, act: Callable[[Any], None]) -> bool:
        """Wake the world and let it act. A world that fails by a class of its own gets back the ones that last worked."""
        world, woke = None, self._own_classes(self.ontology)
        try:
            world = read_object(self.ontology, "world", build_classes(self.ontology)).wake(self.ontology, self.hands)
            act(world)
        except Exception as error:
            self.ontology = world._ontology if world is not None else self.ontology
            changed = [name for name, now in self._own_classes(self.ontology).items()
                       if now.to_dict() != self.sound[name].to_dict()]
            if not changed:
                raise
            for name in changed:
                add_class(self.ontology, self.sound[name])
            traceback.print_exc()
            self.hands.tell({"failed": f"{type(error).__name__}: {error}; {', '.join(changed)} put back as it last worked",
                             "event": ""})
            return False
        self.ontology = world._ontology
        self.sound = woke
        return True


def live(start: Dict[str, Any], hands: Hands) -> None:
    """Let a world live: whoever is named comes to be, then its turns pass."""
    life = Life(start, hands)
    for name, who in start["agents"].items():
        life.step(lambda world: world.spawn(name, who)) or life.step(lambda world: world.spawn(name, who))
    for _ in range(start["turns"]):
        life.step(lambda world: world.live_a_turn())
    hands.tell({"done": True, "ontology": life.ontology.to_xml()})


def main() -> None:
    """What the box runs: hear who is to live in the world, and let it live."""
    given = Hands()
    try:
        live(given.hear(), given)
    except Exception as error:
        traceback.print_exc()
        given.tell({"done": False, "why": f"{type(error).__name__}: {error}"})
