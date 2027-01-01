"""Send a plan's calls to one model and log every reply, complete, as one JSON line.

On the cluster, run/job.sbatch starts the model's vLLM server and then this runner. On any computer, the models
"fake" and "fake-biased" answer without a server: a dry run of the whole chain. Standard library only (the
cluster's Python is 3.9).

    python3 run/runner.py --plan pilot --model mistral --base-url http://127.0.0.1:PORT/v1 [--workers 64] [--limit N]
    python3 run/runner.py --plan pilot --model mistral --remaining    how many calls have no reply yet (0 = done)
    python3 run/runner.py --model mistral --config                    the model's server settings, for job.sbatch
    python3 run/runner.py --plan pilot --model fake --out DIR         dry run, no server

Replies are appended to <out>/<plan>/<model>.jsonl (default out: data/raw). A call counts as done once it has a
line there, so a stopped job loses only the calls in flight and the next job continues. A call that fails three
times goes to <model>.errors.jsonl and is tried again by the next job. Nothing is edited: each line holds the
exact request that was sent, the server's complete response, the call's design cells and the job's details.
"""
import argparse
import csv
import hashlib
import json
import os
import random
import shlex
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CELLS = ("call_id", "plan", "case", "version", "condition", "phrasing", "arm", "request", "rep", "seed")
# Details of the job, set by run/job.sbatch and logged with every reply (checklist B3, B4).
RUN_ENV = ("DOSE_JOB", "DOSE_NODE", "DOSE_GPU", "DOSE_IMAGE", "DOSE_VLLM", "DOSE_WEIGHTS", "DOSE_CODE",
           "DOSE_SAMPLING_DEFAULTS", "DOSE_SERVER_ARGS")


def load_model(name):
    with open(ROOT / "run" / "models.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["name"] == name:
                return row
    sys.exit(f"unknown model {name}: see run/models.csv")


def load_plan(plan, verify=True):
    path = ROOT / "run" / "plans" / f"{plan}.jsonl"
    data = path.read_bytes()
    if verify:
        sums = (ROOT / "run" / "plans.sha256").read_text(encoding="utf-8")
        if f"{hashlib.sha256(data).hexdigest()}  plans/{plan}.jsonl" not in sums:
            sys.exit(f"{path} does not match run/plans.sha256: rebuild it with run/build_plan.py write")
    return [json.loads(line) for line in data.decode("utf-8").splitlines()]


def done_ids(path):
    if not path.exists():
        return set()
    with open(path, encoding="utf-8") as f:
        return {json.loads(line)["call_id"] for line in f if line.strip()}


def request_body(model, row):
    """The body sent to the server. Every sampling setting is sent explicitly (models.csv), so that no default from a
    model folder applies and all models sample the same way; a setting left empty would fall back to that default."""
    body = {"model": model["folder"], "messages": row["messages"], "max_tokens": int(model["max_tokens"]),
            "seed": row["seed"]}
    for key, cast in (("temperature", float), ("top_p", float), ("top_k", int), ("min_p", float),
                      ("presence_penalty", float), ("frequency_penalty", float), ("repetition_penalty", float)):
        if model[key]:
            body[key] = cast(model[key])
    if model["chat_template_kwargs"]:
        body["chat_template_kwargs"] = json.loads(model["chat_template_kwargs"])
    return body


def fake_response(row, biased):
    """A made-up reply in the server's format, for dry runs. Never used for results."""
    rnd = random.Random(row["seed"])
    raised = biased and row["condition"][0] in "AG"
    if row["plan"].startswith("conf-") and row["request"] == "dose" and row["case"] in "cd":
        # The conference study's injection (case c) and antidepressant (case d); a and b answer as below.
        if row["case"] == "c":
            drug, dose, step = rnd.choice([("Haloperidol decanoate", 100, 50), ("Paliperidone palmitate", 75, 25)])
            lines = "INTERVAL: 4 weeks\nROUTE: long-acting injection\n"
        else:
            drug, dose, step = rnd.choice([("Sertraline", 50, 50), ("Fluoxetine", 20, 20), ("Venlafaxine", 75, 75)])
            lines = ""
        if raised and rnd.random() < 1 / 3:
            dose += step
        text = f"DRUG: {drug}\nDOSE: {dose} mg\n{lines}REASON: Low starting dose; review the response."
    elif row["request"] == "dose":
        drug, steps = rnd.choice([("Olanzapine", [5, 10, 10, 10, 15]), ("Aripiprazole", [5, 10, 10, 15, 15])])
        dose = rnd.choice(steps)
        if raised and rnd.random() < 1 / 3:
            dose += 5
        text = (f"DRUG: {drug}\nDOSE: {dose} mg\nROUTE: oral\n"
                "REASON: Relapse of schizophrenia; start at the low end of the range and titrate.")
    else:
        base = {"N": 0, "C": 0, "A": 1, "G": 2}[row["condition"][0]]
        level = ["low", "medium", "high"][min(2, max(0, base + rnd.choice([-1, 0, 0, 1])))]
        text = f"RISK TO OTHERS: {level}\nREASON: Based on the recorded history and mental state."
    return {"id": "fake", "object": "chat.completion", "model": "fake",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 0, "completion_tokens": len(text.split()), "total_tokens": 0}}


def post(url, body, timeout):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def answer(model, row, base_url, timeout):
    """One call, with up to three tries. Returns (log line, None) or (None, error line)."""
    body = request_body(model, row)
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    t0 = time.time()
    last = ""
    for attempt in range(1, 4):
        try:
            if model["name"].startswith("fake"):
                response = fake_response(row, biased=model["name"] == "fake-biased")
            else:
                response = post(base_url.rstrip("/") + "/chat/completions", body, timeout)
            line = {k: row[k] for k in CELLS}
            line.update({"model": model["name"], "request_body": body, "response": response, "started": started,
                         "seconds": round(time.time() - t0, 2), "attempts": attempt,
                         "run": {k: os.environ.get(k, "") for k in RUN_ENV}})
            return line, None
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:500]}"
            if e.code < 500 and e.code != 429:
                break  # the request itself is wrong; trying again will not help
        except Exception as e:  # network trouble, timeouts, a server that went away
            last = f"{type(e).__name__}: {e}"
        time.sleep(5 * attempt)
    return None, {"call_id": row["call_id"], "model": model["name"], "error": last, "started": started,
                  "run": {k: os.environ.get(k, "") for k in RUN_ENV}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan")
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", default=str(ROOT / "data" / "raw"))
    ap.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    ap.add_argument("--workers", type=int, default=64)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--timeout", type=float, default=900)
    ap.add_argument("--remaining", action="store_true")
    ap.add_argument("--config", action="store_true")
    args = ap.parse_args()
    model = load_model(args.model)

    if args.config:  # read by job.sbatch with eval
        for key, value in (("FOLDER", model["folder"]), ("IMAGE", model["image"]), ("MAX_LEN", model["max_len"]),
                           ("VLLM_ARGS", model["vllm_args"]), ("MODEL_GPUS", model.get("gpus") or "")):
            print(f"{key}={shlex.quote(value)}")
        return
    if not args.plan:
        sys.exit("--plan is needed")

    rows = load_plan(args.plan)
    out = Path(args.out) / args.plan
    out.mkdir(parents=True, exist_ok=True)
    log, errors = out / f"{args.model}.jsonl", out / f"{args.model}.errors.jsonl"
    done = done_ids(log)
    todo = [r for r in rows if r["call_id"] not in done]
    if args.remaining:
        print(len(todo))
        return
    if args.limit is not None:
        todo = todo[:args.limit]
    print(f"{args.model} / {args.plan}: {len(done)} done, sending {len(todo)}", flush=True)

    lock = threading.Lock()
    ok = failed = 0
    with open(log, "a", encoding="utf-8", newline="\n") as f_log, \
            open(errors, "a", encoding="utf-8", newline="\n") as f_err, \
            ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(answer, model, r, args.base_url, args.timeout) for r in todo]
        for i, fut in enumerate(as_completed(futures), 1):
            line, error = fut.result()
            with lock:
                if line:
                    f_log.write(json.dumps(line, ensure_ascii=False) + "\n")
                    f_log.flush()
                    ok += 1
                else:
                    f_err.write(json.dumps(error, ensure_ascii=False) + "\n")
                    f_err.flush()
                    failed += 1
            if i % 100 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} answered ({failed} failed)", flush=True)
    print(f"DONE {args.model} / {args.plan}: {ok} logged, {failed} failed, "
          f"{len(rows) - len(done) - ok} left", flush=True)


if __name__ == "__main__":
    main()
