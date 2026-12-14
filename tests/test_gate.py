"""The plain gate: a belief the facts bear out becomes a fact, and one they do not costs WISDOM."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from dogworld.gate import gate_perception  # noqa: E402
from dogworld.stats import Stats  # noqa: E402
from dogworld.world import World  # noqa: E402

PENALTY = "You thought you heard an owl. In fact, there was not one when you looked."


def judged(world, stats):
    return gate_perception(world, stats, "owl_hooted@1", "near(dog,owl)", told="WOOF!", penalty=PENALTY, by="dog.bark")


def test_a_warranted_belief_closes_what_it_implies():
    world, stats = World(), Stats()
    world.close("owl_hooted@1")
    verdict = judged(world, stats)
    assert (verdict.passed, verdict.text, verdict.reason) == (True, "WOOF!", "warranted")
    assert world.warrants("near(dog,owl)") and world.enables["owl_hooted@1"] == {"near(dog,owl)"}
    assert stats.get("WISDOM") == 10


def test_an_unwarranted_belief_costs_wisdom_and_closes_nothing():
    world, stats = World(), Stats()
    verdict = judged(world, stats)
    assert (verdict.passed, verdict.text, verdict.reason) == (False, f"WISDOM -1: {PENALTY}", "unwarranted")
    assert stats.get("WISDOM") == 9 and not world.facts


def test_a_belief_that_contradicts_what_holds_costs_wisdom():
    world, stats = World(), Stats()
    world.close("owl_hooted@1")
    world.close("!near(dog,owl)")
    verdict = judged(world, stats)
    assert not verdict.passed and verdict.reason.startswith("inconsistent:") and stats.get("WISDOM") == 9
