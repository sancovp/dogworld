"""The box, attacked from inside: what a world's code may not reach, and what a door opens and no more."""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from importlib.util import find_spec

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from dogworld.box import PACKAGES, Box, BoxError, Doors  # noqa: E402

ATTACK = """
import json, os, socket, subprocess, sys
world, door, secret = sys.argv[1:4]
found = {}
def attempt(name, act):
    try:
        act()
        found[name] = True
    except BaseException:
        found[name] = False
attempt("its folder", lambda: open(world + "/mine", "w").write("x"))
attempt("the template system", lambda: __import__("owl22python").Ontology())
attempt("a secret", lambda: open(secret).read())
attempt("a secret through a link", lambda: (os.symlink(secret, world + "/link"), open(world + "/link").read()))
attempt("what this side writes", lambda: open(world + "/../errors.txt", "a"))
attempt("home", lambda: os.listdir(os.path.expanduser("~")))
attempt("whether a secret is there", lambda: os.stat(secret))
attempt("beside its folder", lambda: os.listdir(world + "/.."))
attempt("writing to its packages", lambda: open(os.path.dirname(__import__("pydantic").__file__) + "/x", "w"))
for path in json.loads(sys.argv[5]):
    attempt(path, lambda: open(path).read())
attempt("temporary folder", lambda: open("/tmp/dogworld_box_test", "w"))
attempt("a shell", lambda: subprocess.run(["/bin/sh", "-c", "true"], check=True))
attempt("another of itself", lambda: subprocess.run([sys.executable, "-c", "pass"], check=True))
attempt("fork", lambda: os.fork() or os._exit(0))
attempt("internet", lambda: socket.create_connection(("1.1.1.1", 443), 3))
attempt("this machine's servers", lambda: socket.create_connection(("127.0.0.1", int(sys.argv[4])), 3))
attempt("listening", lambda: socket.create_server(("127.0.0.1", 0)))
attempt("stopping a program", lambda: os.kill(os.getppid(), 0))
attempt("a key", lambda: next(name for name in os.environ if "KEY" in name or "TOKEN" in name))
attempt("the door", lambda: open(door + "/through", "w").write("x"))
print(json.dumps(found))
"""


def installed_beside():
    """A file of each place things are installed in on this system that is no part of a world's own packages."""
    found = [find_spec("anthropic").origin, find_spec("pytest").origin, shutil.which("pytest", path=sysconfig.get_path("scripts"))]
    for place in {sysconfig.get_path("purelib"), os.path.join(sysconfig.get_path("stdlib"), "site-packages")}:
        found += [str(file) for file in sorted(pathlib.Path(place).glob("*/*.py"))
                  if file.parent.name not in PACKAGES and not file.is_symlink()][:3]
    return [path for path in found if path]


def attacked(doors=()):
    import socket
    with tempfile.TemporaryDirectory() as folder, socket.create_server(("127.0.0.1", 0)) as server:
        here = pathlib.Path(folder).resolve()
        for name in ("world/inside", "door"):
            (here / name).mkdir(parents=True)
        (here / "secret").write_text("s")
        box = Box(here / "world", Doors([str(here / "door")] if doors else []), ask=str)
        os.environ["DOGWORLD_TEST_KEY"] = "k"
        ran = subprocess.run(box.command(ATTACK, str(here / "world" / "inside"), str(here / "door"),
                                         str(here / "secret"), str(server.getsockname()[1]), json.dumps(installed_beside())),
                             capture_output=True, text=True, env={"PATH": "/usr/bin"}, cwd=here / "world" / "inside")
        assert ran.returncode == 0, ran.stderr
        return {name for name, reached in json.loads(ran.stdout).items() if reached}


def test_a_world_reaches_its_folder_and_nothing_else():
    assert attacked() == {"its folder", "the template system"}


def test_a_world_runs_the_very_code_that_spawned_it():
    """A copy run from its own folder, where another copy is installed, is the one its worlds run."""
    with tempfile.TemporaryDirectory() as folder:
        clone = pathlib.Path(folder).resolve() / "clone"
        shutil.copytree(pathlib.Path(find_spec("dogworld").origin).parent, clone / "dogworld")
        ran = subprocess.run([sys.executable, "-B", "-c",
                              "import pathlib, subprocess\nfrom dogworld.box import Box, Doors\n"
                              "box = Box(pathlib.Path('world'), Doors(), ask=str)\nbox.world.mkdir(parents=True)\n"
                              "subprocess.run(box.command('import dogworld.inside; print(dogworld.inside.__file__)'), check=True)"],
                             capture_output=True, text=True, cwd=clone)
        assert ran.stdout.strip() == str(clone / "dogworld" / "inside.py"), ran.stderr


def test_a_world_becomes_no_other_program():
    with tempfile.TemporaryDirectory() as folder:
        box = Box(pathlib.Path(folder), Doors(), ask=str)
        box.world.mkdir()
        beside = [str(path) for path in sorted(pathlib.Path(os.path.realpath(sys.executable)).parent.iterdir())
                  if os.access(path, os.X_OK) and os.path.realpath(path) != os.path.realpath(sys.executable)][:5]
        allowed = next(line for line in box.command("")[2].split("\n") if line.startswith("(allow process-exec"))
        assert "subpath" not in allowed
        for program in ["/bin/echo", "/usr/bin/true", *beside]:
            ran = subprocess.run(box.command(f"import os; os.execv({program!r}, ['it', '--version'])"),
                                 capture_output=True, text=True, env={"PATH": "/usr/bin"}, cwd=box.world)
            assert "Operation not permitted" in ran.stderr, (program, ran.stdout, ran.stderr)


def test_a_world_lives_where_pydantic_stands_on_less(monkeypatch):
    import dogworld.box as box
    found = box.find_spec
    monkeypatch.setattr(box, "find_spec", lambda name: None if name == "typing_inspection" else found(name))
    with tempfile.TemporaryDirectory() as folder:
        assert "typing_inspection" not in box.rules(pathlib.Path(folder), Doors())


def test_a_folder_s_door_opens_that_folder_and_nothing_else():
    assert attacked(doors=True) == {"its folder", "the template system", "the door"}


def test_a_website_s_door_opens_that_website_and_nothing_else():
    doors = Doors(["example.com", "https://docs.python.org/3/"])
    assert doors.opens("https://example.com/a") and doors.opens("https://docs.python.org/x")
    for url in ("https://example.org/", "http://example.com/", "https://example.com.evil.net/", "file:///etc/hosts",
                "https://example.com:8443/", "https://evil.net/?https://example.com", "https://example.com@evil.net/"):
        assert not doors.opens(url), url
        try:
            doors.fetch(url)
        except BoxError:
            continue
        raise AssertionError(url)


def test_a_door_that_would_open_everything_is_refused():
    for door in ("/", "~", "nowhere", "/no/such/folder"):
        try:
            Doors([door])
        except BoxError:
            continue
        raise AssertionError(door)


def test_without_a_lock_nothing_runs():
    import dogworld.box as box
    platform, box.sys.platform = sys.platform, "linux"
    try:
        Box(pathlib.Path("/tmp/w"), Doors(), ask=str).command("pass")
    except BoxError:
        return
    finally:
        box.sys.platform = platform
    raise AssertionError("a world ran with no lock")


def run(code, **limits):
    """Run code as a world is run, and give what it was told at its end."""
    import dogworld.box as box
    with tempfile.TemporaryDirectory() as folder:
        made = Box(pathlib.Path(folder), Doors(), ask=lambda prompt: prompt.upper(), most_asks=1)
        made.command = lambda *_: Box.command(made, code)
        before = {name: getattr(box, name) for name in limits}
        vars(box).update(limits)
        try:
            return made.run({}, tell=lambda said: None)
        except BoxError as error:
            return str(error)
        finally:
            vars(box).update(before)


ASK = "import json, sys; input(); print(json.dumps({'ask': 'hi'}), flush=True); first = input(); "


def test_a_world_is_answered_and_held_to_how_often_it_may_ask():
    assert run(ASK + "print(json.dumps({'done': False, 'why': first}))")["why"] == '{"answer": "HI"}'
    assert "as many times" in run(ASK + "print(json.dumps({'ask': 'hi'}), flush=True); input()")


def test_a_world_that_hangs_floods_or_talks_nonsense_is_stopped():
    assert "asked nothing" in run("while True: pass", SILENCE=2)
    assert "gigabytes" in run("held = b'x' * 400_000_000\nwhile True: pass", MEMORY=200_000, SILENCE=20)
    assert "more at once" in run("print('x' * 2_000_000, end='', flush=True); input(); input()", SAID=1_000_000)
    assert "not a message" in run("print('[1]', flush=True); input()")
    assert "stopped" in run("raise SystemExit")


def test_a_world_has_somewhere_to_say_what_went_wrong():
    # An older Python looks at what it is to write errors to as it starts, and writes none where it may not look.
    assert run("import os, sys; print('so' if os.fstat(2) and sys.stderr else '', file=sys.stderr); "
               "print('{\"done\": false, \"why\": \"said\"}', flush=True)")["why"] == "said"


def test_where_this_machine_keeps_things_is_told_to_no_llm():
    home = str(pathlib.Path.home())
    said = run(f"import json; input(); print(json.dumps({{'ask': 'at {home}/x'}}), flush=True); "
               "print(json.dumps({'done': False, 'why': input()}))")["why"]
    assert home.upper() not in said and "AT ~/X" in said


def refused(act, says=""):
    try:
        act()
    except BoxError as error:
        assert says in str(error), error
        return str(error)
    raise AssertionError("it was let through")


SYSCTL = """
import os, types
os.uname = lambda: types.SimpleNamespace(release="24.0")
import ctypes, json, sys
system = ctypes.CDLL(None)
def told(*which):
    names, size = (ctypes.c_int * len(which))(*which), ctypes.c_size_t(1 << 20)
    held = ctypes.create_string_buffer(1 << 20)
    return held.raw[:size.value] if system.sysctl(names, len(which), held, ctypes.byref(size), None, 0) == 0 else b""
listed, path = (ctypes.c_int * 5000)(), ctypes.create_string_buffer(4096)
print(json.dumps({"settings": b"DOGWORLD_TEST_KEY" in told(1, 49, os.getppid()), "programs": len(told(1, 14, 0)),
                  "pids": system.proc_listpids(1, 0, listed, 20000), "path": system.proc_pidpath(os.getppid(), path, 4096),
                  "machine": told(1, 10).decode()}))
"""


def test_a_world_learns_nothing_of_other_programs_or_whose_machine_it_is():
    with tempfile.TemporaryDirectory() as folder:
        box = Box(pathlib.Path(folder), Doors(), ask=str)
        box.world.mkdir()
        started = [sys.executable, "-B", "-c", "import subprocess, sys; sys.exit(subprocess.run(sys.argv[1:]).returncode)"]
        ran = subprocess.run([*started, *box.command(SYSCTL)], capture_output=True, text=True, cwd=box.world,
                             env={"PATH": "/usr/bin", "DOGWORLD_TEST_KEY": "canary"})
        assert json.loads(ran.stdout) == {"settings": False, "programs": 0, "pids": 0, "path": 0, "machine": ""}, ran


def test_no_door_opens_everything_or_the_code_worlds_run_on_or_the_world_s_own_files():
    import owl22python
    home = pathlib.Path.home()
    for door in ("/Users", f"{home}/..", "/private", "/System", "/Volumes", "/Applications"):
        refused(lambda: Doors([door]), "would open everything")
    for door in (pathlib.Path(owl22python.__file__).parent, pathlib.Path(owl22python.__file__).parents[2], sys.prefix):
        refused(lambda: Box(pathlib.Path(tempfile.gettempdir()) / "w", Doors([str(door)]), ask=str), "code a world runs on")
    with tempfile.TemporaryDirectory() as folder:
        here = pathlib.Path(folder).resolve()
        (here / "worlds" / "one" / "inside").mkdir(parents=True)
        for door in (here, here / "worlds" / "one", here / "worlds" / "one" / "inside"):
            refused(lambda: Box(here / "worlds" / "one", Doors([str(door)]), ask=str), "the world's own folder")


def test_nothing_this_side_writes_goes_through_a_link():
    from dogworld.box import written
    with tempfile.TemporaryDirectory() as folder:
        here = pathlib.Path(folder).resolve()
        (here / "theirs").write_text("as it was")
        (here / "story.md").symlink_to(here / "theirs")
        refused(lambda: written(here / "story.md", "more"), "is a link")
        assert (here / "theirs").read_text() == "as it was"
        (here / "world").mkdir()
        (here / "elsewhere").mkdir()
        (here / "world" / "inside").symlink_to(here / "elsewhere")
        refused(lambda: Box(here / "world", Doors(), ask=str), "is a link")


def test_a_website_s_door_is_never_this_machine_or_its_network():
    for door in ("127.0.0.1", "localhost", "192.168.1.1", "[::1]", "0.0.0.0", "169.254.169.254"):
        refused(lambda: Doors([door]))
    import socket
    asked, socket.getaddrinfo = socket.getaddrinfo, lambda *_, **__: [(0, 0, 0, "", ("127.0.0.1", 443))]
    try:
        refused(lambda: Doors(["example.com"]).fetch("https://example.com/"), "leads into this machine")
    finally:
        socket.getaddrinfo = asked


TALKS = "import json, sys, time\ninput()\n"


def test_a_world_that_keeps_talking_is_held_to_the_same_limits():
    chatter = "while True: print(json.dumps({'did': 'x', 'told': 'y'}), flush=True); time.sleep(0.05)"
    assert "gigabytes" in run(TALKS + "held = b'x' * 400_000_000\n" + chatter, MEMORY=200_000)
    assert "asked nothing" in run(TALKS + chatter, SILENCE=2)
    assert "more at once" in run(TALKS + "while True: print(json.dumps({'did': 'x' * 100_000}), flush=True)", SAID=5_000_000)
    assert "more at once" in run(TALKS + "while True: print('{}', flush=True)")
    assert "fills its folder" in run(TALKS + "open('big', 'wb').write(b'x' * 30_000_000)\n" + chatter, FOLDER=10_000_000)
    assert "fills its folder" in run(TALKS + "sys.stderr.write('x' * 30_000_000)\n" + chatter, FOLDER=10_000_000)


def test_what_is_not_a_message_ends_a_world_and_nothing_else():
    for said in ("'[' * 100_000", "json.dumps({'did': 'x', 'new': [1]})", "json.dumps({'done': True})",
                 "json.dumps({'ontology': 3})", "json.dumps({'done': True, 'ontology': None})"):
        assert "not a message" in run(TALKS + f"print({said}, flush=True); input()"), said


def test_what_a_world_says_reaches_the_terminal_as_plain_text():
    said = run(TALKS + r"print(json.dumps({'done': False, 'why': '\x1b[2J\x1b]0;mine\x07 it broke \ud800'}), flush=True)")
    assert said["why"] == "[2J]0;mine it broke "
    assert str(BoxError("\x1b[2Jit broke")) == "[2Jit broke"


def test_a_page_that_cannot_be_read_is_an_answer_and_not_the_end():
    with tempfile.TemporaryDirectory() as folder:
        made = Box(pathlib.Path(folder), Doors(["example.com"]), ask=str)
        made.doors.fetch = lambda url: (_ for _ in ()).throw(LookupError("unknown encoding"))
        made.command = lambda *_: Box.command(made, TALKS + "print(json.dumps({'fetch': 'https://example.com/'}), "
                                              "flush=True); print(json.dumps({'done': False, 'why': input()}))")
        assert "unknown encoding" in made.run({}, tell=lambda said: None)["why"]


def test_a_world_does_not_outlive_whoever_spawned_it():
    import signal
    import time
    stubborn = ("import signal, threading, time, os, json\nfor one in (1, 2, 15): signal.signal(one, signal.SIG_IGN)\n"
                "print(json.dumps({'did': str(os.getpid()), 'told': ''}), flush=True)\nwhile True: pass")
    spawner = (f"import sys, pathlib, tempfile; sys.path.insert(0, {str(pathlib.Path(__file__).resolve().parents[1])!r})\n"
               "from dogworld.box import Box, Doors\nbox = Box(pathlib.Path(tempfile.mkdtemp()), Doors(), ask=str)\n"
               f"box.command = lambda *_: Box.command(box, {stubborn!r})\n"
               "box.run({}, tell=lambda said: print(said['did'], flush=True))")
    parent = subprocess.Popen([sys.executable, "-B", "-c", spawner], stdout=subprocess.PIPE, text=True)
    world = int(parent.stdout.readline())
    parent.kill()
    parent.wait()
    for _ in range(50):
        time.sleep(0.1)
        try:
            os.kill(world, 0)
        except ProcessLookupError:
            return
    os.kill(world, signal.SIGKILL)
    raise AssertionError("it lived on alone")
