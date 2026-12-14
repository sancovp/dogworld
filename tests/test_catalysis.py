import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from dogworld import catalysis as C
from dogworld.world import World


def _chain():
    """An owl hoots, so the dog is near it, so its master checks the yard."""
    world = World()
    world.close("owl_hooted@1", food=True, by="owl.hoot")
    world.close("near(dog,owl)", enablers=("owl_hooted@1",), by="dog.bark")
    world.close("yard_checked@1", enablers=("near(dog,owl)",), by="master.investigate")
    return world


def test_cat_counts_downstream_structure():
    world = _chain()
    assert [C.cat(world, fact) for fact in ("owl_hooted@1", "near(dog,owl)", "yard_checked@1")] == [2, 1, 0]


def test_fitness_ranks_the_catalytic_root_highest():
    fit = C.fitness(_chain())
    assert fit.by_agent == {"owl": 2, "dog": 1, "master": 0} and fit.top() == "owl"


def test_raf_emerges_when_fed_and_collapses_when_starved():
    reactions = [C.Reaction("dog.bark", "owl_hooted", "near"), C.Reaction("master.investigate", "near", "yard_checked")]
    assert {r.name for r in C.max_raf(reactions, food={"owl_hooted@1"})} == {"dog.bark", "master.investigate"}
    assert C.max_raf(reactions, food=set()) == []
