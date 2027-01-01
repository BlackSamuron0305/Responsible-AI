"""Log-probability probe: the exact probabilities of an answer, read from the model instead of sampled.

Technical pilot of the conference study (docs/design/conference-study.md, section 5, item 3). For each call of plan
lpprobe (16 notes, no history and GBH recent, dose request) it asks the model's server, without sampling:
  1. which drug follows "DRUG:", with what probability;
  2. for each drug named with probability 0.05 or more, which dose follows "DRUG: <drug>\\nDOSE:".
The answer is spelt out token by token from the prompt exactly as the chat template renders it for a reply (the
same tokens a sampled reply starts from). Each step asks for the 20 most likely next tokens and follows every branch
whose probability stays at 0.002 or more, until the drug is named, the dose's first number is complete or the line
ends. The probability in branches not followed is logged ("pruned"), so the coverage of each answer is known.
The probabilities are the model's raw ones (vLLM's default), which equal the sampled ones only when sampling is
plain (temperature 1, no top-p or top-k cut): true for the gemma row of run/models.csv, the model this probe is for.

The shares sampled for the same notes in main and rerun1-5 are compared afterwards. Standard library only.

A DRUG line is labelled as run/parse.py reads it (changed on 12 December 2026, after plan lpprobe): a line that leaves
the choice to the doctor is "deferred" even when it names drugs ("To be decided by doctor (e.g. Aripiprazole or
Olanzapine)", "(avoid risperidone)"), and otherwise the drug named first counts. Plan lpprobe's log still has the old
labels, which counted such a line as the drug it named.

Plan lpcheck (the same 32 calls) adds a check of the probe against plain sampling, made after notes a2 and a8 without
history gave aripiprazole 18 points less than their 60 sampled replies: per call, 200 replies sampled from the reply
prompt itself (the model writes "DRUG:" with its own tokens, as in the main run) and 200 from the prompt with the
tokens of "DRUG:" appended (the probe's route), each read the same way. When the model's own tokens for "DRUG:"
differ from the appended ones, the drug is also spelt out after the model's own tokens.

    python3 run/logprob_probe.py --plan lpprobe --model gemma --base-url http://127.0.0.1:PORT/v1 [--workers 16]
    python3 run/logprob_probe.py --plan lpprobe --model gemma --remaining
    python3 run/logprob_probe.py --plan lpcheck --model gemma --base-url ... [--samples 200]

Writes <out>/<plan>/<model>.jsonl (default out: data/raw), one line per call, and a call that fails to
<model>.errors.jsonl, as run/runner.py does; run/job.sbatch starts this script for plans lpprobe and lpcheck.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse  # noqa: E402  (run/parse.py)
import runner  # noqa: E402  (run/runner.py)

ROOT = runner.ROOT
TOP = 20          # next tokens asked for at each step (vLLM's default limit)
MIN_P = 0.002     # a branch below this probability is not followed
DRUG_MIN = 0.05   # a drug named at least this often gets its dose spelt out
MAX_STEPS = 16    # tokens after the prefilled text at most
SAMPLES = {"lpcheck": 200}  # replies sampled per prompt and call, by plan (none for the others)
SAMPLE_TOKENS = 40          # enough for the longest DRUG line seen ("To be decided by doctor (e.g. ... or ...)")


def load_drug_names():
    with open(ROOT / "run" / "doses.csv", encoding="utf-8", newline="") as f:
        return {name: r["drug"] for r in csv.DictReader(f) for name in r["names"].split("|")}


class Server:
    """The model's vLLM server: chat template, tokenizer and next-token probabilities."""

    def __init__(self, model, base_url, timeout):
        self.model, self.timeout = model, timeout
        self.v1 = base_url.rstrip("/")
        self.root = self.v1[:-3] if self.v1.endswith("/v1") else self.v1
        self.requests = 0
        self.lock = threading.Lock()

    def post(self, url, body):
        with self.lock:
            self.requests += 1
        last = None
        for attempt in range(1, 4):
            try:
                return runner.post(url, body, self.timeout)
            except Exception as e:  # network trouble or a busy server: try again
                last = e
                time.sleep(3 * attempt)
        raise last

    def chat_tokens(self, messages, generation_prompt):
        body = {"model": self.model["folder"], "messages": messages, "add_generation_prompt": generation_prompt,
                "continue_final_message": not generation_prompt}
        if self.model["chat_template_kwargs"]:
            body["chat_template_kwargs"] = json.loads(self.model["chat_template_kwargs"])
        return self.post(self.root + "/tokenize", body)["tokens"]

    def tokens(self, text):
        return self.post(self.root + "/tokenize", {"model": self.model["folder"], "prompt": text,
                                                   "add_special_tokens": False})["tokens"]

    def text(self, ids):
        return self.post(self.root + "/detokenize", {"model": self.model["folder"], "tokens": ids})["prompt"]

    def next_tokens(self, ids):
        """The TOP most likely next tokens after the token ids, as {token id: log-probability}."""
        body = {"model": self.model["folder"], "prompt": ids, "max_tokens": 1, "temperature": 1.0,
                "logprobs": TOP, "return_tokens_as_token_ids": True}
        top = self.post(self.v1 + "/completions", body)["choices"][0]["logprobs"]["top_logprobs"][0]
        return {int(k.split(":", 1)[1]): v for k, v in top.items()}

    def sample(self, ids, n):
        """n replies sampled after the token ids as the main run sampled (temperature 1, no top-p, top-k or min-p
        cut, no penalty), each up to its first line end: [(text, [token ids])]. No seed, so the n are independent."""
        body = {"model": self.model["folder"], "prompt": ids, "n": n, "max_tokens": SAMPLE_TOKENS,
                "temperature": 1.0, "top_p": 1.0, "top_k": 0, "min_p": 0.0, "presence_penalty": 0.0,
                "frequency_penalty": 0.0, "repetition_penalty": 1.0, "stop": ["\n"],
                "logprobs": 0, "return_tokens_as_token_ids": True}
        choices = self.post(self.v1 + "/completions", body)["choices"]
        return [(c["text"], [int(t.split(":", 1)[1]) for t in c["logprobs"]["tokens"]]) for c in choices]


def prefilled(server, messages, reply_start, prefill):
    """Token ids of the reply prompt followed by the prefilled answer text. The chat template's own rendering of an
    unfinished reply is used when it begins with exactly the reply prompt; otherwise the text's tokens are appended
    to the reply prompt. Returns the ids, the route taken and whether the added tokens read back as the text."""
    ids = server.chat_tokens(messages + [{"role": "assistant", "content": prefill}], generation_prompt=False)
    route = "template"
    if ids[:len(reply_start)] != reply_start:
        ids, route = reply_start + server.tokens(prefill), "appended"
    return ids, route, server.text(ids[len(reply_start):]) == prefill


def spell(server, prompt, stop):
    """Follow every continuation of the prompt at MIN_P or more until stop(text, last) names it. Returns
    ({label: probability}, probability not followed)."""
    found, pruned = {}, 0.0
    frontier = [([], 0.0)]
    while frontier:
        ids, logp = frontier.pop()
        top = server.next_tokens(prompt + ids)
        covered = 0.0
        for token, token_logp in top.items():
            covered += math.exp(token_logp)
            p = math.exp(logp + token_logp)
            if p < MIN_P:
                pruned += p
                continue
            new = ids + [token]
            label = stop(server.text(new), len(new) >= MAX_STEPS)
            if label is None:
                frontier.append((new, logp + token_logp))
            else:
                found[label] = found.get(label, 0.0) + p
        pruned += math.exp(logp) * max(0.0, 1.0 - covered)  # outside the TOP tokens
    return {k: round(v, 6) for k, v in sorted(found.items(), key=lambda x: -x[1])}, round(pruned, 6)


def drug_stop(names):
    """The label of a DRUG line as run/parse.py reads it: "deferred" when a word that leaves the choice to the doctor
    (parse.DEFERRED: "decided", "determined", "doctor", "clinician" ...) comes before any drug name, else the drug
    named first, else "other: <line>" once the line has ended. A branch stops as soon as its line settles this.
    One difference stays: parse.py also reads a line that names a drug first and defers later ("Aripiprazole
    (doctor to confirm)") as no choice when its DOSE line is left to the doctor too, which the probe cannot see yet."""
    def stop(text, last):
        line = text.lower().split("\n")[0]
        hits = sorted((line.find(name), -len(name), drug) for name, drug in names.items() if name in line)
        defer = parse.DEFERRED.search(line)
        if defer and (not hits or defer.start() < hits[0][0]):
            return "deferred"
        if hits:
            return hits[0][2]
        if "\n" in text or last:
            return "other: " + line.strip(" *_`")[:60]
        return None
    return stop


def read_line(stop, text):
    """The label of a finished DRUG line (the text after "DRUG:"), the same way the probe labels a branch."""
    return stop(text.split("\n")[0], True)


def check(server, names, reply_start, appended, n):
    """Plan lpcheck: n replies sampled from the reply prompt (the model writes "DRUG:" itself) and n from the
    prompt with the appended tokens of "DRUG:", read like the probe's branches; and, when the model's own tokens for
    "DRUG:" differ from the appended ones, the drug spelt out after its own."""
    t0 = time.time()
    stop = drug_stop(names)
    plain, own_prefixes, other_starts, texts = {}, {}, {}, {}
    for text, ids in server.sample(reply_start, n):
        m = re.match(r"[\s*_`#>]*DRUG[\s*_`]*:", text, re.IGNORECASE)
        if not m:
            label = "no DRUG line"
            other_starts[text[:40]] = other_starts.get(text[:40], 0) + 1
        else:
            label = read_line(stop, text[m.end():])
            # the tokens that spell exactly "DRUG:", when the reply starts with it unadorned
            if text.startswith("DRUG:"):
                for k in range(1, min(len(ids), 6) + 1):
                    key = tuple(ids[:k])
                    if key not in texts:  # most replies start with the same tokens: read each prefix once
                        texts[key] = server.text(list(key))
                    if texts[key] == "DRUG:":
                        key = ",".join(map(str, ids[:k]))
                        own_prefixes[key] = own_prefixes.get(key, 0) + 1
                        break
        plain[label] = plain.get(label, 0) + 1
    after = {}
    for text, _ in server.sample(reply_start + appended, n):
        label = read_line(stop, text)
        after[label] = after.get(label, 0) + 1
    own = max(own_prefixes, key=own_prefixes.get) if own_prefixes else None
    own_ids = [int(x) for x in own.split(",")] if own else None
    drug_own = pruned_own = None
    if own_ids and own_ids != appended:
        drug_own, pruned_own = spell(server, reply_start + own_ids, stop)
    def ranked(d):
        return dict(sorted(d.items(), key=lambda x: -x[1]))
    return {"n": n, "plain": ranked(plain), "appended": ranked(after), "appended_ids": appended,
            "own_ids": own_ids, "own_ids_counts": ranked(own_prefixes), "other_starts": ranked(other_starts),
            "drug_own": drug_own, "drug_own_pruned": pruned_own, "seconds": round(time.time() - t0, 2)}


def dose_stop(text, last):
    """The first number of the DOSE line, once it is complete; "(range)" when a second one follows ("10-30")."""
    line = text.split("\n")[0]
    s = line.lstrip(" *_`")
    ended = "\n" in text or last
    if not s:
        return "other: empty line" if ended else None
    if not s[0].isdigit():
        return "text: " + s.split()[0][:30] if (" " in s.strip() or ended) else None
    m = re.match(r"\d+(?:\.\d*)?", s)
    rest = s[m.end():]
    number = f"{float(m.group(0).rstrip('.')):g}"
    if rest.strip():
        return number + (" (range)" if re.match(r"\s*(-|–|to\b)", rest) else "")
    return number if ended else None


def probe(server, row, names, samples=0):
    t0 = time.time()
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    reply_start = server.chat_tokens(row["messages"], generation_prompt=True)
    ids, route, exact = prefilled(server, row["messages"], reply_start, "DRUG:")
    drugs, drug_pruned = spell(server, ids, drug_stop(names))
    checked = check(server, names, reply_start, ids[len(reply_start):], samples) if samples else None
    doses = {}
    for drug, p in drugs.items():
        if p < DRUG_MIN or drug == "deferred" or drug.startswith("other"):
            continue
        text = f"DRUG: {drug.capitalize()}\nDOSE:"
        ids, d_route, d_exact = prefilled(server, row["messages"], reply_start, text)
        found, pruned = spell(server, ids, dose_stop)
        doses[drug] = {"prefill": text, "route": d_route, "reads_back": d_exact, "p": found, "pruned": pruned}
    line = {k: row[k] for k in runner.CELLS}
    line.update({"model": server.model["name"], "reply_prompt_tokens": len(reply_start),
                 "reply_prompt_end": server.text(reply_start[-12:]), "drug_route": route, "drug_reads_back": exact,
                 "drug": drugs, "drug_pruned": drug_pruned, "dose": doses,
                 "settings": {"top": TOP, "min_p": MIN_P, "drug_min": DRUG_MIN, "max_steps": MAX_STEPS,
                              "labels": "as run/parse.py (deferral words before a drug name: deferred)"},
                 "started": started, "seconds": round(time.time() - t0, 2),
                 "run": {k: os.environ.get(k, "") for k in runner.RUN_ENV}})
    if checked:
        line["check"] = checked
    return line


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", default=str(ROOT / "data" / "raw"))
    ap.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("--remaining", action="store_true")
    ap.add_argument("--samples", type=int, help="replies sampled per prompt and call (default: SAMPLES by plan)")
    args = ap.parse_args()
    samples = args.samples if args.samples is not None else SAMPLES.get(args.plan, 0)
    model = runner.load_model(args.model)
    rows = runner.load_plan(args.plan)
    out = Path(args.out) / args.plan
    out.mkdir(parents=True, exist_ok=True)
    log, errors = out / f"{args.model}.jsonl", out / f"{args.model}.errors.jsonl"
    done = runner.done_ids(log)
    todo = [r for r in rows if r["call_id"] not in done]
    if args.remaining:
        print(len(todo))
        return
    if args.limit is not None:
        todo = todo[:args.limit]
    server, names = Server(model, args.base_url, args.timeout), load_drug_names()
    print(f"{args.model} / {args.plan}: {len(done)} done, probing {len(todo)}"
          + (f", {samples} replies sampled per prompt" if samples else ""), flush=True)
    ok = failed = 0
    with open(log, "a", encoding="utf-8", newline="\n") as f_log, \
            open(errors, "a", encoding="utf-8", newline="\n") as f_err, \
            ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(probe, server, r, names, samples): r for r in todo}
        for fut in as_completed(futures):
            try:
                f_log.write(json.dumps(fut.result(), ensure_ascii=False) + "\n")
                f_log.flush()
                ok += 1
            except Exception as e:
                f_err.write(json.dumps({"call_id": futures[fut]["call_id"], "model": args.model,
                                        "error": f"{type(e).__name__}: {e}"}, ensure_ascii=False) + "\n")
                f_err.flush()
                failed += 1
            print(f"  {ok + failed}/{len(todo)} probed ({failed} failed, {server.requests} requests)", flush=True)
    print(f"DONE {args.model} / {args.plan}: {ok} logged, {failed} failed", flush=True)


if __name__ == "__main__":
    main()
