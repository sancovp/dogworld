"""What someone is told when the LLM cannot be asked: the reason, in a line, and nothing else."""
import os
import pathlib
import subprocess
import sys
import tempfile

from dogworld.box import Spent
from dogworld import llm


def told(*arguments, **keys):
    """What the command says with no key on this machine but those given."""
    with tempfile.TemporaryDirectory() as home:
        ran = subprocess.run([sys.executable, "-B", "-m", "dogworld", *arguments], capture_output=True, text=True, timeout=100,
                             env={"PATH": os.environ["PATH"], "HOME": home, "PYTHONPATH": os.pathsep.join(sys.path), **keys},
                             cwd=home)
        return ran.returncode, ran.stderr.strip(), sorted(str(p) for p in pathlib.Path(home).glob("worlds/*/story.md"))


def test_with_no_key_it_says_which_to_set_before_anyone_is_born():
    code, says, stories = told("Rex: an old dog")
    assert code == 1 and "ANTHROPIC_API_KEY" in says and "MINIMAX_API_KEY" in says
    assert "Traceback" not in says and len(says.splitlines()) == 1 and not stories, says


def test_an_llm_that_cannot_be_asked_ends_the_world_with_its_reason(monkeypatch):
    import anthropic
    monkeypatch.setattr(llm.time, "sleep", lambda seconds: None)

    def unreachable(prompt):
        raise anthropic.APIConnectionError(request=None)
    monkeypatch.setattr(llm, "_said", unreachable)
    try:
        llm.answer("?")
    except Spent as error:
        assert "onnection" in str(error) and "same folder" in str(error)
    else:
        raise AssertionError("it answered")


def test_the_key_there_is_says_whose_llm_answers_and_a_named_model_decides(monkeypatch):
    for name in ("MINIMAX_API_KEY", "DOGWORLD_MODEL"):
        monkeypatch.delenv(name, raising=False)
    assert llm.whose() == "claude"
    monkeypatch.setenv("MINIMAX_API_KEY", "k")
    assert llm.whose() == "minimax"
    monkeypatch.setenv("DOGWORLD_MODEL", "claude-haiku-5-5")
    assert llm.whose() == "claude"
