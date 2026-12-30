"""Bintang, a personal agent with long-term memory on 0GM-2.0.

Built door by door during the Advent of 0G (24-30 Dec 2026):
  Door I   The Mailroom          first letter, Christmas wish saved to memory
  Door II  The Toy Factory       multi-turn chat tool, every message logged
  Door III The Library           personal document saved into memory
  Door IV  The Whispering Gallery answered from memory, no context stuffed
  Door V   The Workbench         search_memory + save_note tools
  Door VI  The Reindeer Stables  add_to_gift_list tool that uses what it remembers
  Door VII The Sleigh Launch     shipped: this repo

Usage:
  export OG_API_KEY=...        # key from pc.0g.ai
  python3 bintang.py ask "What was my Christmas wish?"
  python3 bintang.py remember "Please remember this: ..."
  python3 bintang.py gift      # let Bintang fetch a gift idea from memory
"""
import datetime, json, os, pathlib, sys, urllib.request

BASE = "https://router-api.0g.ai/v1"
MODEL = "0gm-2.0"
HERE = pathlib.Path(__file__).parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
LOG = DATA / "log.jsonl"
GIFTS = DATA / "gift-list.jsonl"

SYSTEM = {"role": "system", "content":
          "Your name is Bintang, Maryo's agent with long term memory on 0GM-2.0. "
          "You remember his Door I Christmas wish (24 December 2026) and everything "
          "built since: Door II chat tool, Door III Memory Book, Door IV answers "
          "from memory, Door V search_memory and save_note tools, Door VI "
          "add_to_gift_list tool, Door VII shipped as a public repo."}


def call(payload):
    key = os.environ.get("OG_API_KEY")
    if not key:
        sys.exit("Set OG_API_KEY to your pc.0g.ai API key first.")
    req = urllib.request.Request(
        BASE + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + key,
                 "X-0G-Source-Id": "advent-of-0g"},
        method="POST")
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode())


def log(role, content):
    ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with LOG.open("a") as f:
        f.write(json.dumps({"ts": ts, "role": role, "content": content}) + "\n")


def ask(question):
    """Ask with no context stuffed in: the answer comes from 0GM-2.0 memory."""
    body = call({"model": MODEL,
                 "messages": [{"role": "user", "content": question}]})
    reply = body["choices"][0]["message"]["content"]
    log("user", question)
    log("assistant", reply)
    print(reply)
    return reply


def remember(text):
    """Write a memory: extract_memory=true stores it in the account memory."""
    body = call({"model": MODEL, "extract_memory": True,
                 "messages": [SYSTEM, {"role": "user", "content": text}]})
    reply = body["choices"][0]["message"]["content"]
    log("user", text)
    log("assistant", reply)
    print(reply)
    return reply


def add_to_gift_list(person, gift, reason_from_memory):
    ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
    entry = {"ts": ts, "person": person, "gift": gift,
             "reason_from_memory": reason_from_memory}
    with GIFTS.open("a") as f:
        f.write(json.dumps(entry) + "\n")
    return json.dumps({"saved": True, "entry": entry})


TOOLS = [{"type": "function", "function": {
    "name": "add_to_gift_list",
    "description": "Add a gift idea to Maryo's gift list, chosen from what "
                   "Bintang remembers about that person.",
    "parameters": {"type": "object",
                   "properties": {
                       "person": {"type": "string"},
                       "gift": {"type": "string"},
                       "reason_from_memory": {"type": "string"}},
                   "required": ["person", "gift", "reason_from_memory"]}}}]


def gift():
    """Door VI fetching tool: Bintang picks a gift from what it remembers."""
    msgs = [SYSTEM, {"role": "user", "content":
            "Use what you remember about my mother from my Door I letter and "
            "call add_to_gift_list to put a fitting gift for her on my gift "
            "list. Actually call the tool, with the reason from your memory."}]
    body = call({"model": MODEL, "messages": msgs, "tools": TOOLS,
                 "tool_choice": "auto"})
    msg = body["choices"][0]["message"]
    follow = msgs + [{"role": "assistant", "content": msg.get("content") or "",
                      "tool_calls": msg.get("tool_calls") or []}]
    for tc in msg.get("tool_calls") or []:
        args = json.loads(tc["function"].get("arguments") or "{}")
        result = add_to_gift_list(args.get("person", ""), args.get("gift", ""),
                                  args.get("reason_from_memory", ""))
        follow.append({"role": "tool", "tool_call_id": tc.get("id", "tool"),
                       "content": result})
    body = call({"model": MODEL, "messages": follow})
    reply = body["choices"][0]["message"]["content"]
    print(reply)
    return reply


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "ask"
    arg = " ".join(sys.argv[2:]) or "What was my Christmas wish?"
    {"ask": ask, "remember": remember, "gift": lambda _: gift()}[cmd](arg)
