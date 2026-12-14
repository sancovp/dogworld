"""One question to the LLM, one answer: MiniMax when its key is there, else Claude, both through the anthropic library.

Keys are read from the environment each time, and are kept and shown nowhere: `MINIMAX_API_KEY`, or what the anthropic
library reads by itself, `ANTHROPIC_API_KEY` or a sign-in. `DOGWORLD_MODEL` names another model of either.
"""
from __future__ import annotations

import os
import time
from typing import Any, Dict

from .box import Spent

MINIMAX = "https://api.minimax.io/anthropic"
MODELS = {"minimax": "MiniMax-M2.7-highspeed", "claude": "claude-opus-5-5"}
NO_KEY = "there is no key for an LLM: set ANTHROPIC_API_KEY for Claude, or MINIMAX_API_KEY for MiniMax"
ROOM = 32_000  # tokens for one answer: a thinking model spends most of its words before it answers


def whose() -> str:
    """Whose LLM answers: the one the model is named for, else the one there is a key for."""
    named = os.environ.get("DOGWORLD_MODEL", "").lower()
    if named:
        return "claude" if named.startswith("claude") else "minimax"
    return "minimax" if os.environ.get("MINIMAX_API_KEY") else "claude"


def ready() -> None:
    """Refuse to begin with no key for anyone's LLM."""
    import anthropic

    if whose() == "minimax":
        there = os.environ.get("MINIMAX_API_KEY")
    else:
        client = anthropic.Anthropic()
        there = any(getattr(client, name, None) for name in ("api_key", "auth_token", "credentials"))
    if not there:
        raise Spent(NO_KEY)


def answer(prompt: str, *, tries: int = 4) -> str:
    """One question, answered whole. An LLM that cannot be asked ends the world there, to go on another time."""
    import anthropic

    for left in reversed(range(tries)):
        try:
            said = _said(prompt)
        except (anthropic.APIConnectionError, anthropic.InternalServerError, anthropic.RateLimitError) as error:
            if not left:
                raise Spent(f"the LLM cannot be asked now: {error}; spawn the world again with the same folder "
                            "to go on") from None
            said = ""
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError, anthropic.NotFoundError) as error:
            raise Spent(f"the LLM refuses the key or the model: {error}") from None
        if said.strip():
            return said
        time.sleep(5 * (tries - left))
    raise ValueError("the LLM gave no answer")


def _said(prompt: str) -> str:
    """What the LLM says to one question. It is streamed, because a long answer outlasts a plain request."""
    import anthropic

    asked: Dict[str, Any] = {"model": os.environ.get("DOGWORLD_MODEL") or MODELS[whose()], "max_tokens": ROOM,
                             "messages": [{"role": "user", "content": prompt}]}
    if whose() == "minimax":
        client = anthropic.Anthropic(api_key=os.environ.get("MINIMAX_API_KEY", ""), base_url=MINIMAX)
        # In the body, which every version of the library passes on as it is.
        started = client.messages.stream(extra_body={"temperature": 0.7}, **asked)
    elif asked["model"] == MODELS["claude"]:
        # What this model declines, another of Anthropic's answers within the same request.
        started = anthropic.Anthropic().beta.messages.stream(
            betas=["server-side-fallback-2026-07-01"], extra_body={"fallbacks": "default"}, **asked)
    else:
        started = anthropic.Anthropic().messages.stream(**asked)
    with started as stream:
        message = stream.get_final_message()
    if message.stop_reason == "refusal":
        raise RuntimeError("the LLM declined to answer")
    return "".join(block.text for block in message.content if block.type == "text")
