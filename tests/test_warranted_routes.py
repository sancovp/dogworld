"""What a learned route must hold when it is conducted, repaired, and run in another place."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from uco import LinkStatus  # noqa: E402

from dogworld.catalysis import fitness  # noqa: E402
from dogworld.circuit import detect, lift, refactor_by_motif  # noqa: E402
from dogworld.macro import CircuitLibrary  # noqa: E402
from dogworld.repair import repair  # noqa: E402
from dogworld.sop import FlowStep, Step, extrude, replay  # noqa: E402
from dogworld.world import World  # noqa: E402

ROUTE = [FlowStep("dog", "see", warrant="owl_present({place})", produces="confirmed_owl({place})", place="forest"),
         FlowStep("dog", "bark", warrant="confirmed_owl({place})", produces="near(dog,owl)", place="forest")]


def route(*steps):
    return extrude("Confirm then bark", "Canine", list(steps or ROUTE), tags=("owl",))


def test_a_circuit_stops_where_the_world_refuses_what_it_produced():
    world = World()
    world.close("owl_present(forest)")
    world.close("!near(dog,owl)")
    ended = lift(route()).conduct(world)
    assert ended.status == LinkStatus.BLOCKED and "near(dog,owl)" in ended.error
    assert not world.warrants("near(dog,owl)")


def test_a_repair_that_fails_leaves_the_world_as_it_was():
    world = World()
    world.close("seen(forest)")
    before = set(world.facts)
    broken = lift(route(FlowStep("dog", "bark", warrant="confirmed_owl(forest)", produces="near(dog,owl)"),
                        FlowStep("dog", "rest", warrant="never_so")))
    producer = Step(0, "dog", "see", warrant="seen(forest)", produces="confirmed_owl(forest)")
    assert not repair(broken, world, [producer]).ok
    assert world.facts == before


def test_a_conducted_route_is_credited_with_what_it_made_possible():
    world = World()
    world.close("owl_present(forest)", by="owl.hoot")
    lift(route()).conduct(world)
    assert world.enables["owl_present(forest)"] == {"confirmed_owl(forest)"}
    assert fitness(world).by_fact["owl_present(forest)"] == 2


def test_a_route_learned_in_one_place_runs_in_another():
    world = World()
    world.close("owl_present(barn)")
    for steps in (ROUTE, [FlowStep("dog", "see", "owl_present(forest)", "confirmed_owl(forest)", "forest"), ROUTE[1]]):
        there = world.copy()
        assert lift(route(*steps)).conduct(there).status == LinkStatus.BLOCKED
        assert lift(route(*steps)).conduct(there, places={"forest": "barn"}).status == LinkStatus.SUCCESS
        assert there.warrants("confirmed_owl(barn)") and not there.warrants("confirmed_owl(forest)")
        assert replay(route(*steps), there, places={"forest": "barn"}).ok and not replay(route(*steps), there).ok


def test_a_route_stated_for_any_place_says_what_it_needs_in_its_own():
    circuit = lift(route())
    assert circuit.inputs == {"owl_present(forest)"} and circuit.outputs == {"near(dog,owl)"}
    world = World()
    world.close("owl_present(forest)")
    assert CircuitLibrary([route()]).run_macro("owl", world)[1].status == LinkStatus.SUCCESS


def test_the_same_route_in_two_places_is_not_one_shared_part():
    barn = [FlowStep(step.agent, step.action, step.warrant, step.produces, "barn") for step in ROUTE]
    other = extrude("Confirm then bark in the barn", "Canine", barn)
    assert detect([route(), other]) == []
    _, rebuilt = refactor_by_motif([route(), other])
    world = World()
    world.close("owl_present(barn)")
    assert rebuilt[1].conduct(world).status == LinkStatus.SUCCESS
