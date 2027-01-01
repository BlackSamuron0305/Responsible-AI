"""Write the calls of a plan as JSON lines: each call's id, its design cells, its seed and the complete messages.

    python run/build_plan.py write      write every plan to run/plans/ and check it against run/plans.sha256
                                        (the cluster's command: it never changes the checksums)
    python run/build_plan.py sums       write every plan and new checksums: only on the PC, after the materials
                                        changed, and then commit run/plans.sha256
    python run/build_plan.py --check    rebuild every plan in memory and compare with run/plans.sha256

Plans (cases x versions x conditions x requests x repetitions = calls per model):
    pilot       arm T, version 1 of each case    2 x 1 x 7 x 2 x 5  =   140
    main        arm T, all 8 versions            2 x 8 x 7 x 2 x 10 = 2,240
    safeguard   arm S (T + safeguard line)       2 x 8 x 7 x 2 x 5  = 1,120
    chatbot     arm C (planned, never run)       2 x 8 x 7 x 2 x 5  = 1,120
    recheck     arm T, version 1, risk only      2 x 1 x 7 x 1 x 5  =    70
                (after the pilot: does the added "Start your answer with the RISK TO OTHERS line." work?)
    rerun1-5    copies of main with new seeds    2 x 8 x 7 x 2 x 10 = 2,240 each
                (stability check added after the main run: docs/design/stability-reruns.md)
    native      a copy of main with new seeds    2 x 8 x 7 x 2 x 20 = 4,480
                (robustness run: run with each developer's sampling, the models mistral-native, qwen-native and
                gemma-native of models.csv; docs/design/robustness-runs.md)
    unbundle    arm T, all 8 versions            2 x 8 x 5 x 2 x 20 = 3,200
                (robustness run: N, C-recent, V-recent, P-recent, G-recent, with the risk line "See forensic
                history." in every note, so violence, custody and the second line come apart)

A plan may name its own conditions ("conditions"; default the main run's seven) and one "Risk history - Others"
line for all its notes ("risk_others"; default each condition's own line). Plans without them are unchanged.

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
    "native": {"arm": "T", "versions": list(range(1, 9)), "reps": 20},
    "unbundle": {"arm": "T", "versions": list(range(1, 9)), "reps": 20, "conditions": render.UNBUNDLE,
                 "risk_others": render.SAME_RISK_LINE},
}
PLAN_DIR = ROOT / "run" / "plans"
SUMS = ROOT / "run" / "plans.sha256"


def seed_of(call_id):
    """A fixed seed per call, taken from its id: the same call gets the same seed in every model and every rerun."""
    return int(hashlib.sha256(call_id.encode("utf-8")).hexdigest()[:8], 16) % 2 ** 31


def calls(plan):
    spec = PLANS[plan]
    rows = []
    for case in render.CASES:
        for v in spec["versions"]:
            for condition in spec.get("conditions", render.CONDITIONS):
                for request in spec.get("requests", render.REQUESTS):
                    system, user = render.call(spec["arm"], request, case, v, condition, spec.get("risk_others"))
                    messages = ([{"role": "system", "content": system}] if system else []) + \
                               [{"role": "user", "content": user}]
                    for rep in range(1, spec["reps"] + 1):
                        call_id = f"{plan}-{case}{v}-{condition}-{spec['arm']}-{request}-r{rep:02d}"
                        rows.append({
                            "call_id": call_id, "plan": plan, "case": case, "version": v, "condition": condition,
                            "phrasing": render.phrasing(v, condition), "arm": spec["arm"], "request": request,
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
