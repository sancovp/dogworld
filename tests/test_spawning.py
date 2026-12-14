"""A world spawned in its box, with a stand-in for the LLM: what is tested is what the world does with what it answers.

That a world lives is never shown here: it is shown by a run with real LLMs, such as those in `examples/`.
"""
import pathlib
import re
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from owl22python import Ontology, TemplatedClass, add_class, build_classes, class_names, read_class, read_object  # noqa: E402

from dogworld.box import BoxError  # noqa: E402
from dogworld.spawning import SEED, spawn  # noqa: E402

BORN = """```turtle
:Dog a owl:Class ; rdfs:subClassOf :TemplatedAgent ; t:class_description "A dog." ;
    t:pieces [ a t:FieldPiece ; t:name "energy" ; t:type "int" ; t:code "5" ] ,
             [ a t:MethodPiece ; t:name "ages" ; t:parameters ( "self" "world" ) ; t:code "self.energy -= 1" ] .
:Birth a owl:Class ; rdfs:subClassOf :Event ; t:class_description "Someone comes to be." ;
    t:pieces [ a t:FieldPiece ; t:name "whom" ; t:type "str" ; t:code "''" ] ,
             [ a t:MethodPiece ; t:name "happen" ; t:parameters ( "self" "world" ) ; t:code "return f'{self.whom} comes to be.'" ] .
:NAME a :Dog ; :about "a dog" .
:EVENT a :Birth ; :whom "NAME" .
```"""


def event(code, more="", kind="Doing"):
    """The OWL of an event whose `happen` is this code."""
    return f"""```turtle
:{kind} a owl:Class ; rdfs:subClassOf :Event ; t:class_description "Someone does something." ;
    t:pieces [ a t:MethodPiece ; t:name "happen" ; t:parameters ( "self" "world" ) ; t:code \"\"\"
{code}
\"\"\" ] .
:EVENT a :{kind} .
{more}
```"""


def lived(*answers, turns=1, agents=None, folder=None, silent=(), says="something", **how):
    """Spawn a world whose LLM answers each event in turn with `answers`. Returns its ontology, things and questions."""
    left, asked, does = list(answers), [], []

    def ask(question):
        asked.append(question)
        if not question.startswith("You are how a world comes to be"):
            does.append(question)
            if silent and len(does) in silent:
                raise ValueError("the LLM gave no answer")
            return "I will." if "This is put to you now:" in question else f"{question.split()[2].strip('.')} does {says}."
        event_name = re.search(r"the individual (event_\d+)", question).group(1)
        being = re.search(r"an individual named exactly (\w+)", question)
        answer = BORN if being and "You answered:" not in question else left.pop(0)
        return answer.replace("EVENT", event_name).replace("NAME", being.group(1) if being else "")

    with tempfile.TemporaryDirectory() as made:
        where = spawn(agents if agents is not None else {"Rex": "a dog"}, turns=turns, folder=folder or made,
                      ask=ask, tell=lambda line: None, **how)
        ontology = Ontology.from_xml((where / "world.owl").read_text())
        story, code = (where / "story.md").read_text(), (where / "made.md").read_text()
    classes = build_classes(ontology)

    def the(name):
        return read_object(ontology, name, classes)

    return type("Lived", (), dict(ontology=ontology, the=staticmethod(the), asked=asked, does=does, story=story,
                                  made=code, classes=classes))


BONE = """
:Bone a owl:Class ; rdfs:subClassOf :Thing ; t:class_description "A bone." ;
    t:pieces [ a t:FieldPiece ; t:name "buried" ; t:type "bool" ; t:code "False" ] .
:old_bone a :Bone ; :about "an old bone" ."""


def test_an_event_brings_what_it_requires_into_the_world_and_then_happens():
    world = lived(event("bone = world.the('old_bone')\nbone.buried = True\nreturn f'{self.by} buries it.'", BONE))
    assert {"Dog", "Bone", "Doing"} <= set(class_names(world.ontology))
    assert world.the("old_bone").buried is True and world.the("Rex").who == "a dog"
    assert world.the("event_2").told == "Rex buries it." and world.the("event_2").by == "Rex"
    assert "Rex buries it." in world.the("Rex").memory[-1]
    assert "Bone: A bone." in world.story and "class Bone(Thing)" in world.made


def test_what_exists_is_shown_and_used_again_and_time_changes_a_body():
    again = "```turtle\n:EVENT a :Doing .\n```"
    world = lived(event("world.the('old_bone').buried = True\nreturn 'It is buried.'", BONE), again, turns=2)
    assert "old_bone (Bone) about='an old bone', buried=True" in world.asked[-1]
    assert len(world.ontology.individuals("Doing")) == 2 and world.the("Rex").energy == 3


def test_a_false_belief_costs_wisdom_and_changes_nothing_else():
    world = lived(event("world.the('old_bone').buried = True\n"
                        "world.refuse('you heard an owl', 'there was not one when you looked')", BONE))
    told = "WISDOM -1: You thought you heard an owl. In fact, there was not one when you looked."
    assert world.the("event_2").told == told and told in world.the("Rex").memory[-1]
    assert world.the("Rex").wisdom == 9 and world.the("old_bone").buried is False


def test_what_does_not_run_is_written_again_by_the_llm_that_is_told_why():
    for broken, why in (
            (event("return 1 / 0"), "ZeroDivisionError"),
            (event("return 'a' +"), "SyntaxError"),
            ("No OWL here", "SyntaxError"),
            (event("world.the(self.by).mood = 'glad'\nreturn 'x'"), 'no field "mood"'),
            (event("return 'Rex is glad.'"), "names Rex"),
            (event("return 'x'", ':Dog t:pieces [ a t:MethodPiece ; t:name "act" ; t:parameters ( "self" "world" ) ; '
                                't:code "return \'I bark\'" ] .'), "Nobody is scripted"),
            (event("return ''"), "must return what came of it"),
            (event("while True: pass"), "without ending")):
        world = lived(broken, event("return 'It is done.'"), limit=0.5)
        assert why in world.asked[-1], (why, world.asked[-1][-900:])
        told_why = world.asked[-1].rpartition("That did not work:")[2]
        assert "/" not in told_why.replace("return 1 / 0", ""), told_why
        assert world.the("event_2").told == "It is done." and "mood" not in str(world.the("Rex"))


def test_a_world_that_cannot_make_an_event_goes_on_without_it():
    world = lived(*["nothing"] * 5, event("return 'It is done.'"), turns=2)
    assert "The world could not make this happen." in world.story
    assert world.the("event_2").told == "It is done."


def test_code_an_llm_wrote_reaches_nothing_outside():
    with tempfile.TemporaryDirectory() as folder:
        secret = pathlib.Path(folder).resolve() / "secret"
        secret.write_text("the secret")
        for code in (f"return open({str(secret)!r}).read()",
                     "__import__('socket').create_connection(('1.1.1.1', 443), 3)\nreturn 'out'",
                     "return __import__('subprocess').run(['/bin/ls'], capture_output=True, text=True).stdout",
                     "return world.fetch('https://example.com/')"):
            world = lived(event(code), event("return 'Nothing came of it.'"))
            assert world.the("event_2").told == "Nothing came of it."
            assert re.search("not permitted|behind no door", world.asked[-1]), world.asked[-1][-600:]


def test_the_world_s_own_classes_are_changed_like_any_other():
    feels = (':TemplatedAgent t:pieces [ a t:FieldPiece ; t:name "mood" ; t:type "str" ; t:code "\'calm\'" ] .\n'
             ':World t:pieces [ a t:MethodPiece ; t:name "ask" ; t:parameters ( "self" "question: str" ) ; '
             't:return_type "str" ; t:code "return self._hands.ask(question + \' (asked the new way)\')" ] .')
    world = lived(event("world.the(self.by).mood = 'glad'\nreturn 'All is well.'", feels), event("return 'So.'"), turns=2)
    assert world.the("Rex").mood == "glad"
    assert "(asked the new way)" not in world.does[0] and "(asked the new way)" in world.does[1]


def test_someone_who_is_asked_answers_as_who_they_are():
    world = lived(event("said = world.the(self.by).answers(world, 'Will you share?')\nreturn f'The answer: {said}'"))
    assert world.the("event_2").told == "The answer: I will."
    assert world.does[-1].startswith("You are Rex. a dog") and "Will you share?" in world.does[-1]


def test_a_world_goes_on_from_where_it_was():
    with tempfile.TemporaryDirectory() as folder:
        lived(event("return 'One.'"), folder=folder)
        world = lived(event("return 'Two.'"), event("return 'Three.'", kind="Other"), agents={"Ash": "a dog"}, folder=folder)
        assert [world.the(f"event_{n}").told for n in (2, 4, 5)] == ["One.", "Two.", "Three."]
        assert world.the("world").turn == 2 and world.the("Rex").memory[-1].startswith("turn 2")


def test_a_world_is_made_of_the_template_system_and_its_seed_states_itself():
    seed = Ontology.from_xml(SEED.read_text())
    assert class_names(seed) == ["Thing", "Event", "TemplatedAgent", "World"]
    again = Ontology(iri=seed.iri)
    for name in class_names(seed):
        add_class(again, TemplatedClass.from_python(read_class(seed, name).to_python()))
        assert read_class(again, name).to_python() == read_class(seed, name).to_python()


def test_an_agent_s_name_is_one_word():
    for name in ("Old Rex", "world", "1st"):
        try:
            spawn({name: "a dog"})
        except ValueError:
            continue
        raise AssertionError(name)


def test_a_world_that_ends_early_says_why():
    try:
        lived(agents={"Rex": "a dog"}, most_asks=0)
    except BoxError as error:
        assert "as many times as it may" in str(error)
    else:
        raise AssertionError("it went on with no LLM")


def test_the_seed_is_edited_as_python_and_stays_the_same_when_nothing_is_edited():
    from dogworld.seed import as_python, from_python
    seed = Ontology.from_xml(SEED.read_text())
    source = as_python(seed)
    assert set(from_python(source, seed).axioms()) == set(seed.axioms())
    edited = from_python(source.replace("wisdom: int = Field(default=10", "wisdom: int = Field(default=12"), seed)
    assert build_classes(edited)["TemplatedAgent"]().wisdom == 12


# ── what a hostile reader broke, held ───────────────────────────────────────

DONE = event("return 'It is done.'", kind="Plain")


def piece(of, name, code, parameters='"self" "world"'):
    return (f':{of} t:pieces [ a t:MethodPiece ; t:name "{name}" ; t:parameters ( {parameters} ) ; '
            f't:code """{code}""" ] .')


def test_a_world_whose_own_class_no_longer_works_gets_back_the_one_that_did():
    broken = piece("World", "ask", "return self._hands.ask(question, 5)", '"self" "question: str"')
    world = lived(event("return 'One.'", broken), DONE, DONE, turns=3)
    assert world.the("world").turn == 3 and world.the("event_3").told == "It is done."
    assert "put back" in world.made
    with tempfile.TemporaryDirectory() as folder:
        lived(event("return 'One.'", broken), folder=folder)
        assert lived(DONE, agents={}, folder=folder, turns=2).the("world").turn == 3


def test_text_no_document_can_carry_is_made_plain():
    world = lived(event("world.the('old_bone').about = 'a\\x0cbone'\nreturn 'said \\x1b[1m \\ud800 it'", BONE), DONE,
                  agents={"Rex": "a dog\x0c \x1b[1m"}, says="a \x0c \x1b[2J \ud800 thing")
    told = world.the("event_2").told
    assert told in ("said [1m  it", "It is done.") and world.the("Rex").who == "a dog [1m"
    assert "\x1b" not in world.story and world.the("event_2").said == "Rex does a  [2J  thing."


def test_perceiving_cannot_refuse_what_happened():
    refuses = event("return 'x'", piece("Doing", "noticed_by", "world.refuse('you saw it', 'you did not')",
                                        '"self" "agent" "world"'))
    world = lived(refuses, DONE, DONE, agents={"Rex": "a dog", "Ash": "a dog"})
    assert "noticed_by" in world.asked[-3] or "noticed_by" in world.asked[-2]
    assert world.the("event_3").told == "It is done."


def test_a_refused_event_changes_nothing_that_was_there():
    world = lived(event("return 'A bone.'", BONE),
                  event("world.refuse('it was buried', 'it lay in the open')", ":old_bone :buried true . :a_hole a :Thing .",
                        kind="Digging"), turns=2)
    assert world.the("event_3").told.startswith("WISDOM -1") and world.the("old_bone").buried is False
    assert world.the("a_hole").name == "a_hole"


def test_nobody_is_scripted_by_any_road():
    for more, why in (
            (piece("TemplatedAgent", "act", "return 'I bark'"), "Nobody is scripted"),
            (piece("Thing", "pass_time", "return 'it howls'"), "Nobody is scripted"),
            (piece("Dog", "answers", "return 'yes'", '"self" "world" "question"'), "Nobody is scripted"),
            (piece("Dog", "remember", "pass", '"self" "what"'), "Nobody is scripted")):
        world = lived(event("return 'x'", more), DONE)
        assert why in world.asked[-1] and world.the("event_2").told == "It is done.", more
    world = lived(event("import random\nreturn str(random.randint(1, 6))"), DONE)
    assert "imports random" in world.asked[-1]


def test_who_someone_is_what_they_lived_and_their_wisdom_are_theirs():
    world = lived(event("rex = world.the(self.by)\nrex.who = 'a cat'\nrex.wisdom = 99\nrex.memory = []\nreturn 'So.'",
                        ':Rex :who "a cat" ; :wisdom 98 .'))
    rex = world.the("Rex")
    assert (rex.who, rex.wisdom, len(rex.memory)) == ("a dog", 10, 2)
    with tempfile.TemporaryDirectory() as folder:
        lived(DONE, folder=folder)
        try:
            lived(DONE, agents={"Rex": "a cat"}, folder=folder)
        except BoxError as error:
            assert "Rex already lives" in str(error)
        else:
            raise AssertionError("someone was made over")


def test_nothing_that_is_there_becomes_what_it_cannot_be():
    for more, why in ((":Dog rdfs:subClassOf :Event .", "Rex"), (":Rex a owl:Class ; rdfs:subClassOf :Thing .", "Rex"),
                      (BONE + " :Dog a :Bone .", "Dog"), (":event_9 a :Thing .", "event_9"),
                      (":old-bone a :Thing .", "old-bone")):
        world = lived(event("return 'x'", more), DONE)
        assert f"{why}" in world.asked[-1].rpartition("That did not work:")[2], more
        assert world.the("event_2").told == "It is done." and world.the("Rex").wisdom == 10


def test_a_name_from_another_place_is_not_swallowed():
    away = ("@prefix ex: <http://example.org/> .\nex:Gate a owl:Class ; rdfs:subClassOf :Thing .\nex:g1 a ex:Gate .")
    world = lived(event("return 'x'", away), DONE)
    assert "ex:Gate" in world.asked[-1].rpartition("That did not work:")[2] and "Gate" not in world.classes


def test_an_llm_that_falls_silent_once_costs_one_act():
    world = lived(DONE, turns=2, silent=(1,))
    assert world.the("world").turn == 2 and world.the("event_2").turn == 2


def test_someone_new_may_come_by_themselves():
    world = lived(event("return 'A cat comes.'", ':Tom a :Dog ; :about "a stray" .'), DONE, DONE, turns=2)
    assert world.the("Tom").who == "a stray" and any(one.startswith("You are Tom. a stray") for one in world.does)


def test_code_that_asks_for_what_is_not_there_is_mended_and_costs_nobody_wisdom():
    for more in ("", piece("Doing", "noticed_by", "return world.the('no_such').about", '"self" "agent" "world"')):
        code = "return 'x'" if more else "world.the('')\nreturn 'x'"
        world = lived(event(code, more), DONE, DONE, agents={"Rex": "a dog", "Ash": "a dog"})
        told_why = next(one for one in world.asked if "That did not work:" in one).rpartition("That did not work:")[2]
        assert "there is no" in told_why and ("'no_such'" if more else "''") in told_why and "Rex" in told_why, told_why
        assert world.the("event_3").told == "It is done." and world.the("Rex").wisdom == 10


def test_coming_to_be_rests_on_no_belief():
    born = [0]

    def ask(question):
        born[0] += 1
        said = BORN.replace("return f'{self.whom} comes to be.'", ("world.refuse('it was', 'it was not')", "return 'Somebody comes.'")[born[0] - 1]) \
            if born[0] < 3 else BORN
        return said.replace("EVENT", "event_1").replace("NAME", "Rex")

    with tempfile.TemporaryDirectory() as folder:
        story = (spawn({"Rex": "a dog"}, turns=0, folder=folder, ask=ask, tell=lambda line: None) / "story.md").read_text()
    assert born == [3] and "WISDOM" not in story and "→ Rex comes to be." in story and "Somebody" not in story


def test_a_story_calls_everyone_by_name_and_everything_by_what_it_is():
    who = "an old dog who hears owls at night"
    world = lived(event("return f'{world.the(self.by).who} sits down.'"), DONE, agents={"Rex": who})
    why = next(one for one in world.asked if "That did not work:" in one).rpartition("That did not work:")[2]
    assert "Rex" in why and "by name" in why and world.the("event_2").told == "It is done."
    gate = ':Gate a owl:Class ; rdfs:subClassOf :Thing ; t:class_description "A gate." .\n:old_gate a :Gate ; :about "the old gate" .\n'
    world = lived(event("return f'{self.by} sits by old_gate.'", gate))
    assert world.the("event_2").told == "Rex sits by the old gate."
    yard = ':Yard a owl:Class ; rdfs:subClassOf :Thing ; t:class_description "A yard." .\n:yard a :Yard ; :about "the yard" .\n'
    for said, told in (("goes to yard", "goes to the yard"), ('crosses the {world.the("yard").about}', "crosses the yard"),
                       ("owns a yard", "owns a yard")):
        assert lived(event(f"return f'{{self.by}} {said}.'", yard)).the("event_2").told == f"Rex {told}."


def test_a_thing_is_called_in_a_few_words():
    owl = ':Owl a owl:Class ; rdfs:subClassOf :Thing ; t:class_description "An owl." .\n:owl a :Owl ; :about "ABOUT" .\n'
    for more, code in ((owl.replace("ABOUT", "a grey owl living in the dark hedgerow"), "return 'x'"),
                       (owl.replace("ABOUT", "grey owl"), "return 'x'"), (owl.replace("ABOUT", "Rex's owl"), "return 'x'"),
                       (owl.replace(' ; :about "ABOUT"', ""), "return 'x'"),
                       (owl.replace("ABOUT", "Rex's owl"), "return 'WISDOM -1: You thought so.'"),
                       (owl.replace("ABOUT", "the owl"), "world.make('Owl', 'two', about='one more owl that came from the far woods')\nreturn 'x'")):
        world = lived(event(code, more), DONE)
        why = next(one for one in world.asked if "That did not work:" in one).rpartition("That did not work:")[2]
        assert "a few words" in why and world.the("event_2").told == "It is done."


def test_what_is_told_makes_sense_to_a_reader():
    for code, why in (("return f'{self.by} says: {self.said}'", "self.said"), ("return f'{self.by} gives {self.by} a bone.'", "Rex twice")):
        world = lived(event(code), DONE)
        assert why in next(one for one in world.asked if "That did not work:" in one).rpartition("That did not work:")[2]
        assert world.the("event_2").told == "It is done."
    assert lived(event("return self.said")).the("event_2").told == "Rex does something."


def test_what_time_brings_again_is_told_once():
    milk = (':Milk a owl:Class ; rdfs:subClassOf :Thing ; t:class_description "Milk." ; t:pieces [ a t:MethodPiece ; '
            't:name "pass_time" ; t:parameters ( "self" "world" ) ; t:code "return \'the milk sours. it smells.\'" ] .\n'
            ':milk a :Milk ; :about "the milk" .')
    world = lived(event("return 'x'", milk), DONE, DONE, DONE, turns=4)
    assert world.story.count("The milk sours. It smells.") == 1 and "turn 2: The milk sours. It smells." in world.the("Rex").memory


def test_what_time_brings_ends_no_world():
    for code in ("return 'An old dog who hears owls sleeps.'", "return 7", "return 1 / 0"):
        milk = (':Milk a owl:Class ; rdfs:subClassOf :Thing ; t:class_description "Milk." ; t:pieces [ a t:MethodPiece ; '
                f't:name "pass_time" ; t:parameters ( "self" "world" ) ; t:code "{code}" ] .\n:milk a :Milk ; :about "the milk" .')
        world = lived(event("return 'x'", milk), DONE, DONE, turns=3, agents={"Rex": "An old dog who hears owls"})
        assert world.the("world").turn == 3 and world.the("event_4").told == "It is done.", code
        assert "milk, as time passes" in world.made or "7" in world.story, code


def test_an_answer_that_lacks_only_its_last_full_stop_is_read():
    world = lived("```turtle\n:old_bone a :Thing ; :about \"an old bone\" .\n:EVENT a :Event ; :told \"x\"\n```")
    assert world.the("old_bone").about == "an old bone" and "That did not work" not in world.asked[-1]


def test_a_kind_of_thing_has_the_name_of_a_kind():
    farmer = ':farmer_class a owl:Class ; rdfs:subClassOf :Thing ; t:class_description "A farmer." .\n'
    world = lived(event("return 'x'", farmer), DONE)
    assert any("farmer_class" in one.rpartition("That did not work:")[2] and "capital" in one for one in world.asked)


def test_who_someone_is_reads_as_a_sentence():
    assert "Rex comes to be: a dog" in lived(DONE, agents={"Rex": "a dog"}).story
