"""Dogworld — say who lives in a world and spawn it; everything else in it comes to be because something needed it.

    from dogworld import spawn
    spawn({"Rex": "an old dog who is sure he hears owls", "Hilda": "the farmer"}, turns=5)

The world is an OWL ontology and its code is stated there. Every agent is an LLM. Every event requires what it needs to
have happened; what the world lacks of that, an LLM writes in OWL, and it joins the world. Nothing is scripted.
"""
from .box import BoxError, Doors
from .spawning import spawn

__all__ = ["BoxError", "Doors", "spawn"]
__version__ = "0.3.1"
