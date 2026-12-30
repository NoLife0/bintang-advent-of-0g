# Bintang

A personal agent with long-term memory on **0GM-2.0**, built door by door
during the **Advent of 0G** (24-30 Dec 2026) by Maryo (GitHub @NoLife0).

Bintang is a journal that answers: it remembers across conversations, so a
question asked days later, with no context stuffed into the prompt, is
answered from memory.

## The seven doors

| Door | Date | What was built |
| --- | --- | --- |
| I The Mailroom | 24 Dec | First letter to Bintang, Christmas wish saved to memory |
| II The Toy Factory | 25 Dec | Multi-turn chat tool, every message logged |
| III The Library | 26 Dec | Personal document (the Bintang Memory Book) saved into memory |
| IV The Whispering Gallery | 27 Dec | Answered from memory alone: the wish, Door II, Door III |
| V The Workbench | 28 Dec | Tools: `search_memory` and `save_note`, plus a memory write |
| VI The Reindeer Stables | 29 Dec | Fetching tool `add_to_gift_list`, chosen from what it remembers |
| VII The Sleigh Launch | 30 Dec | Shipped: this public repo, Door IV question asked again |

## Run it

```bash
export OG_API_KEY=...   # API key from pc.0g.ai
python3 bintang.py ask "What was my Christmas wish?"
python3 bintang.py remember "Please remember this: ..."
python3 bintang.py gift
```

Every call goes to `https://router-api.0g.ai/v1` with model `0gm-2.0` and
header `X-0G-Source-Id: advent-of-0g`. Memory writes use
`extract_memory: true`; reads are free and come from the account memory.

Note: everyone who chats with the agent writes into the account's memory,
so Bintang is shared as a personal agent, not a public one.
