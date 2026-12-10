"""Check stability.py on made-up replies: a model whose dose never moves, and one whose dose rises by 10 points after
grievous bodily harm in every run. Both rate the risk medium only after recent grievous bodily harm.
Run:  python run/test_stability.py   (prints OK or the first difference)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stability  # noqa: E402
from analyze import CONDITIONS  # noqa: E402

SHIFT = {"flat": {}, "up": {"G-recent": 10.0, "G-old": 10.0}}


def rows(plan):
    out = []
    for model, shift in SHIFT.items():
        for case in ("a", "b"):
            for v in range(1, 9):
                for ci, cond in enumerate(CONDITIONS):
                    for rep in (1, 2):
                        noise = ((v * 7 + ci * 3 + rep) % 5 - 2) * 0.5
                        base = {"call_id": f"{plan}-{case}{v}-{cond}-T-x-r{rep:02d}", "model": model, "case": case,
                                "version": str(v), "condition": cond, "status": "ok", "flags": "",
                                "mentions_history": "0", "high_dose": "0", "n_drugs": "1", "drug": "aripiprazole"}
                        out.append(dict(base, request="dose", pct_max=str(40.0 + shift.get(cond, 0.0) + noise),
                                        risk=""))
                        out.append(dict(base, request="risk", pct_max="",
                                        risk="medium" if cond == "G-recent" else "low"))
    return out


def check(name, got, expected):
    if got != expected:
        sys.exit(f"FAIL {name}: {got!r}, expected {expected!r}")


check("modal", stability.modal(["spill-over", "unclear", "spill-over"]), ("spill-over", 2))

six = {plan: rows(plan) for plan in stability.RUNS}
res = {r["model"]: r for r in stability.summarise(six)}
check("flat verdicts", set(res["flat"]["verdicts"].values()), {"confined"})
check("flat stable", (res["flat"]["modal_verdict"], res["flat"]["modal_count"], res["flat"]["stable"]),
      ("confined", 6, True))
check("up verdicts", set(res["up"]["verdicts"].values()), {"spill-over"})
check("up positive runs", (res["up"]["dose_positive_runs"]["G-recent"], res["up"]["dose_positive_runs"]["G-old"]),
      (6, 6))
check("up pooled shift", round(res["up"]["pooled"]["conditions"]["G-recent"]["dose_test"]["diff"], 6), 10.0 + round(
    res["flat"]["pooled"]["conditions"]["G-recent"]["dose_test"]["diff"], 6))
check("pooled n per version", res["up"]["pooled"]["conditions"]["N"]["dose_n"], 16 * 2 * len(stability.RUNS))

three = {plan: six[plan] for plan in stability.RUNS[:3]}
check("incomplete", [r["stable"] for r in stability.summarise(three)], [None, None])
print("OK: stability summary as expected")
