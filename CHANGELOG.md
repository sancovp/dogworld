# Changelog

## 0.3.1 — 2026-12-14

On the Python 3.10 that python.org offers, a world could write no errors, so `errors.txt` stayed empty whatever went wrong. It writes
them now.

## 0.3.0 — 2026-12-14

Dogworld is made anew. You say who lives in a world and spawn it, and the rest comes to be. (0.2.0 was never released.)

- **Every agent is an LLM.** In 0.1.0 the main loop picked most acts with seeded random numbers, and an LLM was optional. That
  loop is gone, with its mock agents, its demos, and the figures the README took from them.
- **The world is an OWL ontology.** What an event needs that the world lacks is written in OWL by the LLM, joins the world, and
  runs as code from then on. The world's own classes are stated the same way.
- **Code written by an LLM runs in a locked box**: no internet, no files but its world's folder and the Python it runs on, no
  other program, no keys. A folder or a website is opened for one world by naming it.
- **A belief that is false is refused**, and costs whoever held it a point of wisdom.
- **Everyone answers for themselves.** Where an act needs someone's yes, that agent is asked for it.
- **A world goes on.** Spawn it again with the same folder, and name whoever joins it.
- Claude and MiniMax work as they come; any other LLM is a function you give it.
- Mended in the parts other programs import: a circuit stops where the world refuses what it produced, a failed repair leaves
  no trace, and a learned route runs in places other than the one it was learned in.
- Removed: `abduction`, `agent`, `arbiter`, `engine`, `rng`, `sdt`, `template_agent`, `heaven_agent`, `template`, `seams`.

## 0.1.0 — 2026-06-30

The first engine: an agent's belief became a fact of its world only when another fact warranted it.
