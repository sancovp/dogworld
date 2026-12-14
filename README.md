<p align="center"><img src="https://raw.githubusercontent.com/sancovp/dogworld/HEAD/assets/banner.svg" alt="Dogworld" width="100%"></p>

# Dogworld

![Licence](https://img.shields.io/github/license/sancovp/dogworld) ![Version](https://img.shields.io/pypi/v/dogworld) ![Stars](https://img.shields.io/github/stars/sancovp/dogworld?style=social) ![Last commit](https://img.shields.io/github/last-commit/sancovp/dogworld)

**Say who lives in a world, and spawn it.** Every agent is an LLM. The world is an OWL ontology, and everything in it comes
to be because something that happened needed it. It runs on macOS, with a key for Claude or MiniMax.

```bash
dogworld "Rex: an old farmyard dog, half deaf, forever sure he has just heard an owl" \
         "Hilda: the farmer, tired after the harvest, fond of Rex, who only wants to finish her soup" \
         --turns 4
```

From that world, as it told itself:

> **Turn 1.** Rex lifts his head and calls toward the fields, “Did you hear that?”
>
> **Turn 1.** Hilda calls toward the fields, “Rex, come back here, please.”
>
> **Turn 2.** Rex trots toward the fields, ears cocked and nose lifted, certain the owl is waiting just beyond the tall grass.
>
> → WISDOM -1: You thought the owl was waiting just beyond the tall grass. In fact, there was no owl waiting in the fields.

Nobody wrote any fields. They are there because someone called toward them. There is no owl, because nothing had brought one.
[Read the whole story](https://github.com/sancovp/dogworld/blob/HEAD/examples/rex-and-hilda/story.md), or
[the one about a fisher, a baker and a hungry shepherd](https://github.com/sancovp/dogworld/blob/HEAD/examples/the-hungry-shepherd/story.md).

## The problem it solves

A simulation of agents usually begins with a world somebody built: its rooms, its objects, its verbs, its economy. The
agents pick from them, so what can happen is what was put in.

Here you write only who people are. What they do calls the rest into being, down to the code that makes it work, so you can
watch what nobody planned. In one world a hungry shepherd traded all the wool away for bread, offered some again, and was told it
was gone. The shepherd then asked the baker: “Can I earn a loaf of fresh bread by helping with the baking?” The baker, an LLM too,
was asked, and said yes. Nobody had said a word about work.

An LLM has read about work in a million books, so this is no discovery. It is a turn that no one scripted, between agents who each
answered for themselves, and turns like it are what dogworld is for.

## Install

```
pip install dogworld
```

## First use

Give it an LLM's key, and say who lives there, each as `"Name: who they are"`, the name one word:

```bash
export MINIMAX_API_KEY=…          # or ANTHROPIC_API_KEY, for Claude
dogworld "Tam: a fisher with more herring than she can eat" "Odo: a baker who is sick of fish" --turns 6
```

Give them wants that pull against each other: nothing happens in a world but what they do. The story is told as it goes, and the
world is kept in a folder beneath `worlds/` that you can open, share, or go on with.

## Its interface

<details>
<summary><b>Show its interface</b></summary>

| option | what it does |
|---|---|
| `--turns 6` | how many turns the world lives |
| `--folder rex/` | where it is kept; a world that has lived before goes on from there, and anyone named joins it |
| `--most-asks 200` | how often it may ask the LLM, 500 unless you say |
| `--door ~/letters` or `--door example.com` | one folder or website this world may reach; none unless you say |

The same from Python:

```python
from dogworld import spawn

folder = spawn({"Tam": "a fisher with more herring than she can eat", "Odo": "a baker who is sick of fish"}, turns=6)
spawn({"Bren": "a shepherd with wool to spare"}, turns=3, folder=folder)     # the same world goes on, and Bren joins it
```

`DOGWORLD_MODEL` names another Claude or MiniMax model. For any other LLM, give `spawn` a function that takes a text and
returns one: `ask=`.

| in the folder | what it is |
|---|---|
| `story.md` | what happened |
| `world.owl` | the world and its history, for any OWL tool |
| `made.md` | the code of each kind of thing that came to be, and each try that failed |
| `asked.jsonl` | every question and every answer |
| `inside/`, `errors.txt` | the one folder the world itself can write in, and what it printed |

The package also keeps nine modules of 0.1.0, because other programs import them: `world`, `gate`, `stats`, `sop`, `circuit`,
`macro`, `repair`, `catalysis` and `places`. They learn a sequence of steps from what a store of facts allowed, and run it again
elsewhere. No world uses them, and you can leave them alone.

</details>

## How it works

An agent says what it does, in a sentence. The world then reasons backwards: for that to have happened, what must exist? The
LLM writes what is missing in OWL: a new kind of thing with its fields and its code, the thing itself, and the event. It joins
the ontology, is built into running Python, and the event happens. The next event finds it there.

- **A belief is not a fact.** An act resting on something false is refused, and costs the one who was wrong a point of wisdom,
  which everyone begins with ten of.
- **Everyone answers for themselves.** Where an act needs someone's yes, that agent is asked, and what they say is what happens. The
  LLM that writes the event is told so; nothing but its word holds it to that.
- **What fails is tried again.** Code that does not read, build or run leaves the world as it was. The LLM is told what went
  wrong and writes it again, five times at most. What still fails does not happen, and the story says so.
- **The world can change itself.** Its own classes are stated in the same ontology as everything in it.

**The box.** This code is written by an LLM and run as it comes, so it runs in a locked process: no internet, no files but its
world's folder and the Python it runs on, no other program, none of your keys. If there is no lock, nothing runs. The lock is
macOS's `sandbox-exec`, which works, though Apple calls it deprecated. The tests attack the box from inside. Still, treat a
world as you would any program you did not write, above all when you open a door for it.

**Where it is rough.** A world can lose track. In the shepherd's, herring that was to spoil in two turns is still fresh in the
seventh, a loaf is traded for wool and straight back, and Tam is “she” in one line and “him” in another. In others, someone was paid
twice, or told they were wrong when they were right. Agents act one after another, so a world
is as slow as it is large.

## What it needs

Python 3.10 or later, macOS, and a key for Claude or MiniMax. Every world so far was run on MiniMax, the examples
among them. Claude is new here: if it gives you trouble, an issue is welcome.

| world | agents | turns | questions asked | time | tokens, about |
|---|:-:|:-:|:-:|:-:|:-:|
| Rex and Hilda | 2 | 4 | 22 | 5 minutes | 44,000 in, 6,000 out |
| the hungry shepherd | 3 | 7 | 73 | 13 minutes | 183,000 in, 25,000 out |

What a model spends thinking comes on top of that.

To run the tests, from a copy of this repository: `pip install -e ".[dev]"`, then `pytest`. They ask no LLM.

## Roadmap

| version | what it holds | where it stands |
|---|---|---|
| **0.1.0** | an engine whose agents mostly followed seeded random choices, with an LLM optional | reached |
| **0.3.0** | made anew: every agent an LLM, the world an OWL ontology, its code written as events require it and run in a locked box | reached |
| **0.4.0** | the box on Linux, so a world can live on a server | next |
| **0.5.0** | agents who cannot perceive each other acting at the same time | next |

## Links

[Worlds that lived](https://github.com/sancovp/dogworld/tree/HEAD/examples) · [PyPI](https://pypi.org/project/dogworld/) · [Issues](https://github.com/sancovp/dogworld/issues)

## Changelog

Every release is recorded in [CHANGELOG.md](https://github.com/sancovp/dogworld/blob/HEAD/CHANGELOG.md).

## Licence

MIT License — see [LICENSE](https://github.com/sancovp/dogworld/blob/HEAD/LICENSE).
