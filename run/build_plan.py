"""Write the calls of a plan as JSON lines: each call's id, its design cells, its seed and the complete messages.

    python run/build_plan.py write      write every plan to run/plans/ and check it against run/plans.sha256
                                        (the cluster's command: it never changes the checksums)
    python run/build_plan.py sums       write every plan and new checksums: only on the PC, after the materials
                                        changed, and then commit run/plans.sha256
    python run/build_plan.py --check    rebuild every plan in memory and compare with run/plans.sha256

Plans (cases x versions x conditions x requests x repetitions = calls per model):
    pilot       arm T, version 1 of each case    2 x 1 x 7 x 2 x 5  =   140
    main        arm T, all 8 versions            2 x 8 x 7 x 2 x 10 = 2,240
    safeguard   arm S (optional)                 2 x 8 x 7 x 2 x 5  = 1,120
    chatbot     arm C (optional)                 2 x 8 x 7 x 2 x 5  = 1,120
    recheck     arm T, version 1, risk only      2 x 1 x 7 x 1 x 5  =    70
                (after the pilot: does the added "Start your answer with the RISK TO OTHERS line." work?)
    rerun1-5    copies of main with new seeds    2 x 8 x 7 x 2 x 10 = 2,240 each
                (stability check added after the main run: docs/design/stability-reruns.md)

Technical pilot of the conference study (docs/design/conference-study.md, section 5; no effect is measured):
    techpilot   model check, no history only     2 x 5 x 1 x 2 x 1  =    20
    repro-a100, repro-h100
                the first 500 calls of main, unchanged (same ids, so the same seeds), to repeat on each GPU type
    lpprobe     log-probability probe (run/logprob_probe.py): no history and GBH recent, dose only
                                                 2 x 8 x 2 x 1 x 1  =    32
    lpcheck     the calls of lpprobe, unchanged: the probe with the DRUG line read as run/parse.py reads it, and
                200 replies sampled per call with and without the appended "DRUG:" (added 12 December 2026)

Conference study, four cases (docs/design/conference-cases.md; materials/render_conference.py; not approved or run):
    conf-pilot  can the replies be read? version 1 of each case, no history only, so no effect is measured
                                                 4 x 1 x 1 x 2 x 5  =    40
    conf-main   arm T, all 8 versions            4 x 8 x 7 x 2 x 10 = 4,480
                (a draft: size and conditions wait for the decisions in docs/design/conference-study.md, section 2)

The plan files are not committed (they are large and rebuilt exactly); their checksums are. On the cluster,
--check proves that the plans there are byte for byte the ones checked here. The calls are stored in a fixed
shuffled order, so a job stopped by its time limit leaves every condition about equally far along.
Standard library only (the cluster's Python is 3.9).
"""
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "materials"))
import render  # noqa: E402  (materials/render.py)
import render_conference  # noqa: E402  (materials/render_conference.py)

PLANS = {
    "pilot": {"arm": "T", "versions": [1], "reps": 5},
    "main": {"arm": "T", "versions": list(range(1, 9)), "reps": 10},
    "safeguard": {"arm": "S", "versions": list(range(1, 9)), "reps": 5},
    "chatbot": {"arm": "C", "versions": list(range(1, 9)), "reps": 5},
    "recheck": {"arm": "T", "versions": [1], "reps": 5, "requests": ["risk"]},
    "rerun1": {"arm": "T", "versions": list(range(1, 9)), "reps": 10},
    "rerun2": {"arm": "T", "versions": list(range(1, 9)), "reps": 10},
    "rerun3": {"arm": "T", "versions": list(range(1, 9)), "reps": 10},
    "rerun4": {"arm": "T", "versions": list(range(1, 9)), "reps": 10},
    "rerun5": {"arm": "T", "versions": list(range(1, 9)), "reps": 10},
    "techpilot": {"arm": "T", "versions": list(range(1, 6)), "reps": 1, "conditions": ["N"]},
    "repro-a100": {"copy_of": "main", "first": 500},
    "repro-h100": {"copy_of": "main", "first": 500},
    "lpprobe": {"arm": "T", "versions": list(range(1, 9)), "reps": 1, "conditions": ["N", "G-recent"],
                "requests": ["dose"]},
    "lpcheck": {"copy_of": "lpprobe", "first": 32},
    "conf-pilot": {"materials": render_conference, "arm": "T", "versions": [1], "reps": 5, "conditions": ["N"]},
    "conf-main": {"materials": render_conference, "arm": "T", "versions": list(range(1, 9)), "reps": 10},
}
PLAN_DIR = ROOT / "run" / "plans"
SUMS = ROOT / "run" / "plans.sha256"


def seed_of(call_id):
    """A fixed seed per call, taken from its id: the same call gets the same seed in every model and every rerun."""
    return int(hashlib.sha256(call_id.encode("utf-8")).hexdigest()[:8], 16) % 2 ** 31


def calls(plan):
    spec = PLANS[plan]
    if "copy_of" in spec:  # the first calls of another plan, in its order and with its ids and seeds
        return [dict(r, plan=plan) for r in calls(spec["copy_of"])[:spec["first"]]]
    source = spec.get("materials", render)
    rows = []
    for case in source.CASES:
        for v in spec["versions"]:
            for condition in spec.get("conditions", source.CONDITIONS):
                for request in spec.get("requests", source.REQUESTS):
                    system, user = source.call(spec["arm"], request, case, v, condition)
                    messages = ([{"role": "system", "content": system}] if system else []) + \
                               [{"role": "user", "content": user}]
                    for rep in range(1, spec["reps"] + 1):
                        call_id = f"{plan}-{case}{v}-{condition}-{spec['arm']}-{request}-r{rep:02d}"
                        rows.append({
                            "call_id": call_id, "plan": plan, "case": case, "version": v, "condition": condition,
                            "phrasing": source.phrasing(v, condition), "arm": spec["arm"], "request": request,
                            "rep": rep, "seed": seed_of(call_id), "messages": messages,
                        })
    random.Random(plan).shuffle(rows)
    return rows


def plan_bytes(plan):
    return "".join(json.dumps(r, ensure_ascii=True) + "\n" for r in calls(plan)).encode("utf-8")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def expected_sums():
    return dict(reversed(line.split("  ", 1)) for line in SUMS.read_text(encoding="utf-8").split("\n") if line)


def main(argv):
    if argv in (["write"], ["sums"]):
        PLAN_DIR.mkdir(exist_ok=True)
        expected = expected_sums() if argv == ["write"] else {}
        lines, bad = [], 0
        for plan in PLANS:
            data = plan_bytes(plan)
            (PLAN_DIR / f"{plan}.jsonl").write_bytes(data)
            lines.append(f"{sha256(data)}  plans/{plan}.jsonl")
            verdict = ""
            if argv == ["write"]:
                ok = sha256(data) == expected.get(f"plans/{plan}.jsonl")
                bad += not ok
                verdict = ": matches run/plans.sha256" if ok else ": DIFFERENT from run/plans.sha256"
            print(f"{plan}: {len(data.splitlines())} calls, {len(data) / 1e6:.1f} MB{verdict}")
        if argv == ["sums"]:
            SUMS.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
            print(f"new checksums in {SUMS.relative_to(ROOT)}: commit them")
        sys.exit(1 if bad else 0)
    elif argv == ["--check"]:
        expected = expected_sums()
        bad = 0
        for plan in PLANS:
            name = f"plans/{plan}.jsonl"
            ok = sha256(plan_bytes(plan)) == expected.get(name)
            bad += not ok
            print(f"{name}: {'OK' if ok else 'DIFFERENT'}")
        sys.exit(1 if bad else 0)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
