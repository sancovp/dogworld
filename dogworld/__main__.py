"""`python -m dogworld "Rex: an old dog who guards a farmyard" "Hilda: the farmer" --turns 5`"""
from __future__ import annotations

import argparse

from .box import BoxError
from .spawning import spawn


def main() -> None:
    parser = argparse.ArgumentParser(prog="dogworld", description="Say who lives in a world, and it runs.")
    parser.add_argument("agent", nargs="*", help='who lives in it, each as "Name: who they are"')
    parser.add_argument("--turns", type=int, default=5, help="how many turns it lives")
    parser.add_argument("--folder", help="where the world is kept; one that has lived before goes on")
    parser.add_argument("--door", action="append", default=[], help="a folder or a website this world may reach")
    parser.add_argument("--most-asks", type=int, default=500, help="how often it may ask the LLM")
    given = parser.parse_args()
    agents = {}
    for agent in given.agent:
        name, colon, who = agent.partition(":")
        if not colon or not who.strip():
            parser.error(f'say who they are, as in "Rex: an old dog"; got {agent!r}')
        agents[name.strip()] = who.strip()
    if not agents and not given.folder:
        parser.error("say who lives in the world")
    try:
        folder = spawn(agents, turns=given.turns, folder=given.folder, doors=given.door, most_asks=given.most_asks)
    except (BoxError, ValueError) as error:
        raise SystemExit(f"dogworld: {error}") from None
    print("The world is kept in", folder)


if __name__ == "__main__":
    main()
