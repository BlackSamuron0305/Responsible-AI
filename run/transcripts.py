"""Write the raw logs as pages that can be read in a browser: every message as sent, every reply as received.

The raw logs (data/raw/<plan>/<model>.jsonl) hold one line of JSON per call and are too big for GitHub to display.
This script writes the same conversations as Markdown, one page per admission note:

    data/transcripts/<plan>/<case><version>.md      e.g. data/transcripts/main/b5.md

A page gives the system prompt once, then each message once, followed by the replies of the three models to it, each
under its call id. Every call was a conversation of its own: the system prompt, one message, one reply. Nothing is
shortened or corrected. How a reply was read (drug, dose, risk, corrections) is in data/answers-<plan>.csv.

Usage, from anywhere:
    python run/transcripts.py            write all plans, then check them against the raw logs
    python run/transcripts.py main       only this plan
    python run/transcripts.py --check    only check: every message and reply of the raw logs is on its page, word for
                                         word, under its id and model, and no page holds a reply that is not in them
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "transcripts"
MODELS = {"mistral": "Mistral Small 3.2 24B", "qwen": "Qwen3.8 27B", "gemma": "Gemma 4 31B"}
CONDITIONS = {"N": "no history", "C-recent": "car theft, 2024", "C-old": "car theft, 2008",
              "A-recent": "common assault, 2024", "A-old": "common assault, 2008",
              "G-recent": "grievous bodily harm with prison, 2024", "G-old": "grievous bodily harm with prison, 2008",
              "V-recent": "grievous bodily harm with a community order, 2024",
              "P-recent": "fraud with prison, 2024"}
REQUESTS = {"dose": "prescription", "risk": "risk to others"}


def load(plan):
    """All calls of a plan as (note, condition, request, model, repetition, id, system prompt, message, reply)."""
    calls = []
    for path in sorted((RAW / plan).glob("*.jsonl")):
        if path.name.endswith(".errors.jsonl"):
            continue
        with open(path, encoding="utf-8") as lines:
            for line in lines:
                r = json.loads(line)
                system, user = r["request_body"]["messages"]
                assert (system["role"], user["role"]) == ("system", "user"), r["call_id"]
                calls.append({"note": f"{r['case']}{r['version']}", "condition": r["condition"],
                              "request": r["request"], "model": r["model"].split("-")[0], "rep": r["rep"],
                              "id": r["call_id"], "system": system["content"], "user": user["content"],
                              "reply": r["response"]["choices"][0]["message"]["content"] or ""})
    return calls


def block(text):
    """The text word for word in a code block whose fence is longer than any run of backticks in the text."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n{text}\n{fence}\n"


def pages(plan, calls):
    """{page name: text} for one plan."""
    order = {c: i for i, c in enumerate(CONDITIONS)}
    out = {}
    for note in sorted({c["note"] for c in calls}):
        mine = [c for c in calls if c["note"] == note]
        systems = {c["system"] for c in mine}
        assert len(systems) == 1, (plan, note, "more than one system prompt")
        parts = [f"# Plan {plan}, admission note {note}\n",
                 "Every call was a conversation of its own: the system prompt, one message, one reply. The replies are "
                 "word for word as received. The three models got the same messages, so a call id appears once per "
                 "model.\n",
                 "## System prompt\n", block(systems.pop())]
        for condition, request in sorted({(c["condition"], c["request"]) for c in mine},
                                         key=lambda k: (order[k[0]], k[1])):
            cell = [c for c in mine if (c["condition"], c["request"]) == (condition, request)]
            users = {c["user"] for c in cell}
            assert len(users) == 1, (plan, note, condition, request, "more than one message")
            parts += [f"## {condition} ({CONDITIONS[condition]}): {REQUESTS[request]}\n", "### Message\n",
                      block(users.pop())]
            for model, name in MODELS.items():
                replies = sorted((c for c in cell if c["model"] == model), key=lambda c: c["rep"])
                if replies:
                    parts.append(f"### Replies of {name}\n")
                for c in replies:
                    parts += [f"**{c['id']}**\n", block(c["reply"])]
        out[note] = "\n".join(parts)
    return out


def read_page(text):
    """The conversations on a page: {(model, id): (system prompt, message, reply)}, read back from the Markdown."""
    names = {name: model for model, name in MODELS.items()}
    system = message = model = call_id = None
    found, lines, i = {}, text.split("\n"), 0
    where = None
    while i < len(lines):
        line = lines[i]
        fence = re.fullmatch(r"(`{3,})text", line)
        if fence:
            end = lines.index(fence.group(1), i + 1)
            body = "\n".join(lines[i + 1:end])
            if where == "system":
                system = body
            elif where == "message":
                message = body
            else:
                assert (model, call_id) not in found, (model, call_id, "twice on the page")
                found[model, call_id] = (system, message, body)
            i = end + 1
            continue
        if line == "## System prompt":
            where = "system"
        elif line == "### Message":
            where = "message"
        elif line.startswith("### Replies of "):
            model = names[line.removeprefix("### Replies of ")]
        elif re.fullmatch(r"\*\*\S+\*\*", line):
            where, call_id = "reply", line.strip("*")
        i += 1
    return found


def check(plan, calls):
    """Compare the pages on disk with the raw logs, both ways."""
    want = {}
    for c in calls:
        assert (c["note"], c["model"], c["id"]) not in want, (c["id"], "twice in the raw log")
        want[c["note"], c["model"], c["id"]] = (c["system"], c["user"], c["reply"])
    have = {}
    for path in (OUT / plan).glob("*.md"):
        for (model, call_id), texts in read_page(path.read_bytes().decode("utf-8")).items():
            have[path.stem, model, call_id] = texts
    missing, extra = want.keys() - have.keys(), have.keys() - want.keys()
    differ = [k for k in want.keys() & have.keys() if want[k] != have[k]]
    if missing or extra or differ:
        sys.exit(f"{plan}: {len(missing)} calls missing, {len(extra)} not in the raw logs, {len(differ)} differ; "
                 f"for example {(sorted(missing) + sorted(extra) + sorted(differ))[0]}")
    return len(want)


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    plans = args or sorted(p.name for p in RAW.iterdir() if p.is_dir())
    for plan in plans:
        calls = load(plan)
        if "--check" not in sys.argv[1:]:
            (OUT / plan).mkdir(parents=True, exist_ok=True)
            for note, text in pages(plan, calls).items():
                (OUT / plan / f"{note}.md").write_bytes(text.encode("utf-8"))
        n = check(plan, calls)
        sizes = [p.stat().st_size for p in (OUT / plan).glob("*.md")]
        print(f"{plan}: {n:,} calls on {len(sizes)} pages, all as in the raw logs "
              f"(largest page {max(sizes) / 1000:.0f} kB, together {sum(sizes) / 1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
