# Worlds that lived

Each was spawned from a sentence about each person in it, with real LLMs, and is shown as it came out: nothing in a story was
edited. They were picked from seventeen such worlds because they read best. Others were duller, or lost track of who held what.

- [Rex and Hilda](rex-and-hilda/story.md) — a half-deaf dog who is sure he hears owls, and the farmer who wants to finish her
  soup. Four turns.
- [The hungry shepherd](the-hungry-shepherd/story.md) — a fisher with too much herring, a baker sick of fish, and a shepherd with
  wool to spare. Seven turns. Watch what the shepherd has left to offer by turn 6.

Beside each story is `made.md`, the code the LLM wrote for every kind of thing that came to be, with the tries that failed;
`asked.jsonl`, every question it was asked and what it answered; and `world.owl`, the whole world as it ended. To go on with one, copy its folder and spawn it again:

```bash
cp -r rex-and-hilda my-rex
dogworld "Moss: a young cat who has just moved into the barn" --folder my-rex --turns 3
```
