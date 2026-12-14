"""Spawn a world: say who lives in it, and it runs.

    from dogworld.spawning import spawn
    spawn({"Rex": "an old dog who guards a farmyard and is sure he hears owls"}, turns=5)

Each world has a folder of its own: `story.md`, what happened; `world.owl`, the world as it is; `made.md`, the code of
each kind of thing that came to be, and each try that failed; `asked.jsonl`, every question its LLM was asked and what it
answered; and `inside/`, the only folder the world itself reaches.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Optional, Union

from .box import Box, BoxError, Doors, plain, written

SEED = Path(__file__).with_name("seed.owl")
TAKEN = ("Thing", "Event", "TemplatedAgent", "World")  # what the seed names
TOLD = 4_000  # characters of any one thing that are told


def spawn(agents: Dict[str, str], *, turns: int = 5, folder: Union[str, Path, None] = None, doors: Iterable[str] = (),
          ask: Optional[Callable[[str], str]] = None, most_asks: int = 500,
          limit: float = 10.0, tell: Callable[[str], None] = print) -> Path:
    """Spawn a world in which these agents live, each a name and who it is, and return the world's folder.

    Given the folder of a world that has lived before, it goes on from where it was, the agents joining it. `doors`
    are what this one world may reach beyond its own folder: a folder by its path, a website by its name. `limit` is
    how many seconds the code of one event may work.
    """
    for name, who in agents.items():
        if not re.fullmatch(r"[A-Z]\w*", name) or name in TAKEN:
            raise ValueError(f"{name!r} cannot be an agent's name: use one word that begins with a capital letter")
        agents = {**agents, name: plain(who)}
    if ask is None:
        from .llm import answer as ask, ready
        ready()
    folder = Path(folder or Path("worlds") / time.strftime("%Y-%m-%d-%H%M%S"))
    folder.mkdir(parents=True, exist_ok=True)
    kept = folder / "world.owl"
    begins = kept if kept.exists() else SEED

    def asked(question: str) -> str:
        started = time.time()
        answer = ask(question)
        written(folder / "asked.jsonl", json.dumps(
            {"asked": question, "answered": answer, "seconds": round(time.time() - started, 1)}) + "\n")
        return answer

    def told(said: Dict[str, Any]) -> None:
        if "ontology" in said:
            keep(said["ontology"])
        for name, say in (("story.md", story), ("made.md", made)):
            line = plain(say(said))
            if line:
                written(folder / name, line + "\n\n")
                if say is story:
                    tell(line + "\n")

    def keep(ontology: str) -> None:
        written(folder / "world.owl.new", ontology, anew=True)
        os.replace(folder / "world.owl.new", kept)

    start = {"ontology": begins.read_text(encoding="utf-8"), "agents": agents, "turns": turns, "limit": limit}
    ended = Box(folder, Doors(doors), asked, most_asks).run(start, told)
    if not ended["done"]:
        raise BoxError(f"the world ended early: {ended.get('why')}")
    keep(ended["ontology"])
    return folder


def story(said: Dict[str, Any]) -> str:
    """One thing that happened, as a reader is told it: what was done, what it called into being, what came of it."""
    if "did" not in said:
        return ""
    new = [f"- a new kind of thing, {one['class']}: {_some(one.get('is'))}" if "class" in one else f"- {_some(one.get('shown'))}"
           for one in said.get("new") or []]
    told = "The world could not make this happen." if said.get("lost") else _some(said.get("told"))
    return "\n\n".join(filter(None, [f"**Turn {said.get('turn')}.** {_some(said['did'])}", "\n".join(new), f"→ {told}"]))


def made(said: Dict[str, Any]) -> str:
    """The code that came to be, and what went wrong on the way."""
    if "failed" in said:
        return f"A try that failed, for: {said.get('event')}\n\n    {said['failed']}"
    return "\n\n".join(f"## {new['class']} (turn {said.get('turn')})\n\n```python\n{new.get('python')}\n```"
                       for new in said.get("new") or [] if "class" in new)


def _some(text: Any) -> str:
    """As much of a text as a story tells of one thing."""
    text = str(text)
    return text if len(text) <= TOLD else f"{text[:TOLD]} …"
