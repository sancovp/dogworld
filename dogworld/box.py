"""The box a world runs in: a locked process that reaches nothing but its own folder, and the doors opened for it.

The world's code is written by LLMs while it runs, so it runs where it can do no harm: no internet, no files but its
world's folder and the code it runs on, no other program, no key. What it needs from outside it asks for over a pipe,
and this side decides. This side never opens a file in the world's folder: a world could put a link there that leads anywhere.
"""
from __future__ import annotations

import ipaddress
import json
import os
import re
import select
import shutil
import socket
import subprocess
import sys
import sysconfig
import time
import urllib.parse
import urllib.request
from importlib.util import find_spec
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

SILENCE = 120.0  # seconds a world may work without asking anything before it is taken for stuck
PAGE = 1_000_000  # bytes of a page a world is given
MEMORY = 2_000_000  # kilobytes a world may hold
FOLDER = 500_000_000  # bytes a world may keep in its folder, and as many of its errors
SAID = 50_000_000  # bytes a world may say between one question and the next
MESSAGES = 2_000  # things a world may report between one question and the next
_NOT_PLAIN = re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f\ud800-\udfff\ufffe\uffff]")
# What a world is made with; which of the last four there are depends on how old pydantic is.
PACKAGES = ("dogworld", "owl22python", "pydantic_stack_core", "pydantic", "pydantic_core", "annotated_types",
            "typing_extensions", "typing_inspection")
SYSTEM_FACTS = ("hw.ncpu", "hw.logicalcpu", "hw.activecpu", "hw.pagesize", "hw.pagesize_compat", "hw.memsize",
                "hw.byteorder", "hw.machine", "hw.cputype", "hw.cpusubtype", "hw.cpufamily", "kern.osproductversion", "kern.osrelease",
                "kern.ostype", "kern.osversion", "kern.version", "kern.argmax", "kern.maxfilesperproc", "vm.loadavg")


def plain(text: str) -> str:
    """Text without the characters that steer a terminal or that no document can carry."""
    return _NOT_PLAIN.sub("", text)


class BoxError(RuntimeError):
    """The box cannot be made, or what is in it was stopped."""

    def __init__(self, what: str):
        super().__init__(plain(what))


def written(path: Path, text: str, anew: bool = False) -> None:
    """Add text to a file this side keeps, or write it anew, and never through a link."""
    how = os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | (os.O_TRUNC if anew else os.O_APPEND)
    try:
        opened = os.open(path, how, 0o644)
    except OSError as error:
        if path.is_symlink():
            raise BoxError(f"{path} is a link, and nothing is written through one") from None
        raise error
    with open(opened, "w", encoding="utf-8") as file:
        file.write(text)


class Doors:
    """What one world may reach beyond its folder: the folders and the websites named when it was spawned."""

    def __init__(self, named: Iterable[str] = ()):
        self.folders: List[Path] = []
        self.sites: List[str] = []
        for door in named:
            if door.startswith(("/", "~", "./", "../")):
                folder = Path(door).expanduser().resolve()
                if not folder.is_dir():
                    raise BoxError(f"the door {door} is not a folder")
                if len(folder.parts) < 3 or Path.home().resolve().is_relative_to(folder):
                    raise BoxError(f"the door {door} would open everything; name one folder inside it")
                self.folders.append(folder)
            else:
                site = (urllib.parse.urlsplit(door if "//" in door else f"https://{door}").hostname or "").lower()
                if not re.fullmatch(r"([a-z0-9-]+\.)+[a-z][a-z0-9-]+", site):
                    raise BoxError(f"the door {door} is neither a folder's path nor a website's name")
                self.sites.append(site)

    def opens(self, url: str) -> bool:
        """Whether a page is on a website that has a door."""
        parts = urllib.parse.urlsplit(url)
        return parts.scheme == "https" and parts.port in (None, 443) and (parts.hostname or "").lower() in self.sites

    def hold(self, url: str) -> None:
        """Refuse a page with no door, and a website that leads into this machine or the network it is on."""
        if not self.opens(url):
            raise BoxError(f"{url} is behind no door; the doors open to websites are: {', '.join(self.sites) or 'none'}")
        for found in socket.getaddrinfo(urllib.parse.urlsplit(url).hostname, 443):
            if not ipaddress.ip_address(found[4][0]).is_global:
                raise BoxError(f"{url} leads into this machine or its own network")

    def fetch(self, url: str) -> str:
        """The text of a page, when its website has a door; every page it leads on to is held to the same."""
        doors = self

        class Held(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, request, *rest):
                doors.hold(rest[-1])
                return super().redirect_request(request, *rest)

        self.hold(url)
        with urllib.request.build_opener(Held).open(url, timeout=30) as page:
            return page.read(PAGE).decode(page.headers.get_content_charset() or "utf-8", "replace")


def _python() -> List[Path]:
    """What Python is on this system, without the packages installed in it: the program, what it loads, its library."""
    base, program = Path(sys.base_prefix).resolve(), Path(os.path.realpath(sys.executable))
    found = [Path(sysconfig.get_path("stdlib")), program, Path(sys.prefix) / "pyvenv.cfg",
             base / "Python", _second_program(), *sorted((base / "lib").glob("*.dylib"))]
    return sorted({path.resolve() for path in found if path.exists()})


def _second_program() -> Path:
    """The program Apple's way of building Python starts in its own place, where Python is built so."""
    return Path(sys.base_prefix).resolve() / "Resources/Python.app/Contents/MacOS/Python"


def _origins() -> List[Path]:
    """The file each package a world is made with begins at, for each that is installed."""
    found = [find_spec(name) for name in PACKAGES]
    return [Path(spec.origin) for spec in found if spec is not None and spec.origin]


def _packages() -> List[Path]:
    """Each package a world is made with: its folder, or its file when it is one."""
    return [origin.parent if origin.name == "__init__.py" else origin
            for origin in [found.resolve() for found in _origins()]]


def _installed() -> List[Path]:
    """The folders packages are installed in: this environment's, and those of the Python it was made from."""
    library = Path(sysconfig.get_path("stdlib"))
    found = [*map(sysconfig.get_path, ("purelib", "platlib")), library / "site-packages", library / "dist-packages"]
    return sorted({Path(folder).resolve() for folder in found})


def rules(world: Path, doors: Doors) -> str:
    """The lock, as macOS reads it: everything refused but what is named."""
    def say(path: Path) -> str:
        if '"' in str(path) or "\\" in str(path) or "\n" in str(path):
            raise BoxError(f"a folder's path cannot hold a quote, a backslash or a new line: {path}")
        return f'"{path}"'

    read, write = [*_python(), *_packages()], [world.resolve(), *doors.folders]
    runs = sorted({*_links(), *(link.resolve() for link in _links()), _second_program()})
    above_packages = sorted({path.parent for path in _packages()} | set(_installed()))
    above = sorted({parent for path in [*read, *write, *_links(), *_installed()] for parent in path.parents} | set(_links()))
    return "\n".join([
        "(version 1)", "(deny default)",
        # Asked more widely, the system tells what other programs were started with, their keys among it.
        "(deny sysctl-read)", "(deny process-info*)", "(allow process-info* (target self))",
        f"(allow sysctl-read {' '.join(f'(sysctl-name {say(Path(name))})' for name in SYSTEM_FACTS)})",
        f"(allow process-exec {' '.join(f'(literal {say(path)})' for path in runs)})",
        f"(allow file-read-metadata {' '.join(f'(literal {say(path)})' for path in above)})",
        '(allow file-read* (literal "/") (subpath "/usr/lib") (subpath "/System/Library") '
        '(subpath "/System/Volumes/Preboot/Cryptexes") (subpath "/usr/share/zoneinfo") (subpath "/private/var/db/timezone") '
        '(literal "/dev/null") (literal "/dev/random") (literal "/dev/urandom"))',
        '(allow file-write* (literal "/dev/null"))',
        # An older Python looks at the file its errors go to as it starts, and writes none when it may not. It never opens it.
        f"(allow file-read-metadata (literal {say(world.resolve().parent / 'errors.txt')}))",
        f"(allow file-read* {' '.join(f'(subpath {say(path)})' for path in _python())})",
        # What is installed beside the packages a world is made with stays shut, also where it lies in Python's own library.
        f"(deny file-read* {' '.join(f'(subpath {say(path)})' for path in _installed())})",
        # Python finds a package by the names in the folder that holds it.
        f"(allow file-read* {' '.join(f'(literal {say(path)})' for path in above_packages)})",
        f"(allow file-read* {' '.join(f'(subpath {say(path)})' for path in _packages())})",
        f"(allow file-read* file-write* {' '.join(f'(subpath {say(path)})' for path in write)})"]) + "\n"


def _links() -> List[Path]:
    """Every name that leads from this Python to the program it is, one link after another."""
    found, ahead = [], [Path(os.path.abspath(sys.executable))]
    while ahead:
        path = ahead.pop()
        for part in [*reversed(path.parents), path]:
            if part.is_symlink() and part not in found:
                ahead.append(Path(os.path.abspath(part.parent / os.readlink(part) / path.relative_to(part))))
                found.append(part)
                break
            if part == path:
                found.append(path)
    return found


def _meet(one: Path, other: Path) -> bool:
    """Whether one folder is the other, or holds it."""
    return one.is_relative_to(other) or other.is_relative_to(one)


def _size(folder: Path) -> int:
    """The bytes of every file beneath a folder, going through no link."""
    total, ahead = 0, [folder]
    while ahead and total <= FOLDER:
        try:
            with os.scandir(ahead.pop()) as found:
                for entry in found:
                    if entry.is_dir(follow_symlinks=False):
                        ahead.append(Path(entry.path))
                    total += max(entry.stat(follow_symlinks=False).st_size, 4096)
        except OSError:
            continue  # it was taken away while it was counted
    return total


def _message(line: bytes) -> Dict[str, Any]:
    """One line a world said, when it is one of the things a world may say."""
    try:
        said = json.loads(line)
        is_one = isinstance(said, dict) and all(
            kind in (str, None) and isinstance(held, (str, int, float, bool)) or
            kind is list and isinstance(held, list) and all(isinstance(new, dict) for new in held)
            for name, held in said.items() for kind in [{"new": list, "ontology": str}.get(name)])
        is_one = is_one and all(isinstance(said[name], str) for name in ("ask", "fetch", "ontology") if name in said)
        is_one = is_one and not (said.get("done") and "ontology" not in said)
    except (ValueError, RecursionError):
        is_one = False
    if not is_one:
        raise BoxError("the world said something that is not a message and was stopped")
    return {name: plain(held) if isinstance(held, str) else held for name, held in said.items()}


class Spent(BoxError):
    """A world can ask its LLM no more; it ends there, and can go on another time."""


class Box:
    """A world's process, and the pipe to it.

    `folder` holds `inside/`, the only folder the world reaches, and beside it what this side writes.
    """

    def __init__(self, folder: Path, doors: Doors, ask: Callable[[str], str], most_asks: int = 500):
        self.folder, self.doors, self.ask, self.asks_left = Path(folder).resolve(), doors, ask, most_asks
        self.world = self.folder / "inside"
        self.process: Optional[subprocess.Popen] = None
        if self.world.is_symlink():
            raise BoxError(f"{self.world} is a link; a world's folder is its own")
        for door in doors.folders:
            if _meet(door, self.folder):
                raise BoxError(f"the door {door} and the world's own folder {self.folder} are one inside the other; keep "
                               f"the world elsewhere")
            for path in [*_python(), *_packages(), *_installed()]:
                if _meet(door, path):
                    raise BoxError(f"the door {door} would let a world change {path}, the code a world runs on")

    def command(self, program: str, *arguments: str) -> List[str]:
        """How a program is run in the box, by the very packages this side runs on, wherever each is kept.

        There is no way round the lock: without one, nothing runs.
        """
        lock = shutil.which("sandbox-exec", path="/usr/bin")
        if sys.platform != "darwin" or lock is None:
            raise BoxError("there is no lock for this system yet, and a world never runs without one")
        kept = list(dict.fromkeys(str(path.parent) for path in _packages()))
        return [lock, "-p", rules(self.world, self.doors), sys.executable, "-B", "-I", "-c",
                f"import sys\nsys.path[:0] = {kept!r}\n{program}", *arguments]

    def run(self, start: Dict[str, Any], tell: Callable[[Dict[str, Any]], None]) -> Dict[str, Any]:
        """Run a world until it says it is done, answering what it asks. `tell` is given each thing it reports."""
        self.world.mkdir(parents=True, exist_ok=True)
        written(self.folder / "errors.txt", "")
        with open(self.folder / "errors.txt", "ab") as errors:
            self.process = subprocess.Popen(
                self.command("from dogworld.inside import main\nmain()"), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=errors, cwd=self.world, env={"PATH": "/usr/bin", "LC_ALL": "en_US.UTF-8"})
        # A guard that is no part of the world waits on this side, and stops the world when this side is gone.
        guard = subprocess.Popen(["/bin/sh", "-c", 'read gone; kill -9 "$0"', str(self.process.pid)],
                                 stdin=subprocess.PIPE, start_new_session=True)
        try:
            self._say(start)
            return self._listen(tell)
        finally:
            guard.kill()
            guard.wait()
            self.process.kill()
            self.process.wait()

    def _listen(self, tell: Callable[[Dict[str, Any]], None]) -> Dict[str, Any]:
        for said in self._said():
            if "ask" in said:
                self._answer(lambda: self._asked(said["ask"]))
            elif "fetch" in said:
                self._answer(lambda: self.doors.fetch(said["fetch"]))
            elif "done" in said:
                return said
            else:
                tell(said)
        raise BoxError(f"the world stopped; what it wrote last is in {self.folder / 'errors.txt'}")

    def _asked(self, prompt: str) -> str:
        if self.asks_left <= 0:
            raise Spent("this world has asked the LLM as many times as it may; spawn it again with the same folder to go on")
        self.asks_left -= 1
        return self.ask(prompt.replace(str(Path.home()), "~"))  # an LLM is not told whose machine this is

    def _said(self) -> Iterable[Dict[str, Any]]:
        """Each thing the world says, as long as it keeps to its limits and goes on asking."""
        out, held, looked = self.process.stdout.fileno(), b"", 0.0
        until, size, count = time.monotonic() + SILENCE, 0, 0
        while True:
            if time.monotonic() > looked + 0.5:
                self._hold_to_limits()
                looked = time.monotonic()
            if looked > until:
                raise BoxError(f"the world asked nothing for {SILENCE:.0f} seconds and was stopped")
            if not select.select([out], [], [], 0.5)[0]:
                continue
            read = os.read(out, 65536)
            if not read:
                return
            *lines, held = (held + read).split(b"\n")
            size, count = size + len(read), count + len(lines)
            if size > SAID or count > MESSAGES:
                raise BoxError("the world said more at once than it may and was stopped")
            for line in lines:
                said = _message(line)
                yield said
                if "ask" in said or "fetch" in said:
                    until, size, count = time.monotonic() + SILENCE, 0, 0

    def _hold_to_limits(self) -> None:
        held = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(self.process.pid)], capture_output=True, text=True)
        if int(held.stdout.strip() or 0) > MEMORY:
            raise BoxError(f"the world held more than {MEMORY / 1_000_000:g} gigabytes of memory and was stopped")
        if max(_size(self.world), (self.folder / "errors.txt").stat().st_size) > FOLDER:
            raise BoxError(f"the world fills its folder with more than {FOLDER // 1_000_000} megabytes and was stopped")

    def _answer(self, find: Callable[[], str]) -> None:
        try:
            answer = {"answer": plain(find())}
        except Spent:
            raise
        except Exception as error:  # whatever a page or an LLM does wrong is the world's answer, never its end
            answer = {"refused": f"{type(error).__name__}: {error}"}
        self._say(answer)

    def _say(self, message: Dict[str, Any]) -> None:
        try:
            self.process.stdin.write(json.dumps(message).encode() + b"\n")
            self.process.stdin.flush()
        except BrokenPipeError:
            pass  # it has stopped, which the next read finds
