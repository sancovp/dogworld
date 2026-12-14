"""The seed every world begins from: shown as Python to read or edit, and stated in OWL again from what was edited.

    python -m dogworld.seed > world.py       the seed's classes as Python
    python -m dogworld.seed world.py         the seed, stated again from that file
"""
from __future__ import annotations

import sys
from pathlib import Path

from owl22python import Ontology, TemplatedClass, add_class, class_names, read_class

from .spawning import SEED


def as_python(ontology: Ontology) -> str:
    """Every class an ontology states, as one Python file."""
    definitions = [read_class(ontology, name) for name in class_names(ontology)]
    imports = dict.fromkeys(line for definition in definitions for line in definition.imports)
    return "\n".join([*imports, ""]) + "".join(f"\n\n{definition.render()}\n" for definition in definitions)


def from_python(source: str, ontology: Ontology) -> Ontology:
    """An ontology with every class of its own stated again as a Python file states it."""
    made = ontology.__copy__()
    for name in class_names(ontology):
        add_class(made, TemplatedClass.from_python(source, name))
    return made


def main() -> None:
    seed = Ontology.from_xml(SEED.read_text(encoding="utf-8"))
    if len(sys.argv) > 1:
        edited = from_python(Path(sys.argv[1]).read_text(encoding="utf-8"), seed)
        SEED.write_text(edited.to_xml(), encoding="utf-8")
    else:
        sys.stdout.write(as_python(seed))


if __name__ == "__main__":
    main()
