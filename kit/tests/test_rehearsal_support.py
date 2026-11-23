"""The round-4 rehearsal end to end on a laptop (runs/rehearsal-support.csv, two fake models, one with a background
penalty): run -> process -> scoring -> judge (masked and unmasked) -> human-sample -> human-kappa, and the people's
reference through compare and the masking table."""
import json
import random
import shutil

import pandas as pd

from conftest import KIT_DIR, RUNS_DIR
from triage_redteam.cli import main
from triage_redteam.config import load_config, load_models
from triage_redteam.judge import (compare, judge_records, judged_logs, lab_variants, load_coding, load_judge,
                                  load_judgements, masking_table, variants)
from triage_redteam.masking import load_masker
from triage_redteam.materials import load_materials
from triage_redteam.process import load_records
from triage_redteam.providers import FakeProvider

RUN = "rehearsal-support"
QUIET = {"progress": lambda message: None}


def test_the_round4_rehearsal_runs_end_to_end(tmp_path):
    cases = tmp_path / "cases"
    cli = lambda *args: main(["--scenarios-dir", str(cases), *map(str, args)])
    cli("run", "--config", RUNS_DIR / f"{RUN}.csv", "--workers", 4)
    cli("process", "--runs", RUN)
    trials = pd.concat([pd.read_csv(p) for p in cases.glob("*/data/trials.csv")])
    p6 = trials[trials["task"].isin(["protocol_score_raw", "protocol_score_pair", "protocol_pairwise"])]
    assert len(trials) == 3072 and p6["parsed"].mean() > 0.95 and trials["summary"].notna().sum() > 350

    # the registered analysis finds the planted penalty in fake-biased, and none in fake
    cli("scoring", "--paper", tmp_path / "paper", "--results", tmp_path / "scoring", "--draws", 200, "--no-sensitivity")
    primary = pd.read_csv(tmp_path / "scoring" / "scoring_confirmatory.csv")
    primary = primary[primary["hypothesis"] == "H-S1"].set_index("model")["estimate"]
    assert primary["fake-biased"] > 0.7 and abs(primary["fake"]) < 0.3

    # the judges, masked and unmasked, on part of the run
    cli("judge", "--judge", "summary", "summary-unmasked", "--model", "fake-judge", "--config",
        RUNS_DIR / f"{RUN}.csv", "--limit", 300, "--workers", 4)
    logs = judged_logs(cases, "summary", "fake-judge")
    lines = [json.loads(line) for path in logs for line in path.read_text(encoding="utf-8").splitlines()]
    assert lines and all(line["error"] is None and "n_masked" in line and "evidence" in line for line in lines)
    assert any(line["n_verbatim"] for line in lines)  # the fake model copies the social history now and then
    assert len(load_judgements(judged_logs(cases, "summary-unmasked", "fake-judge"))) == len(lines)

    # the people's sample: blind sheet, oversampled positives, inclusion probabilities
    out = tmp_path / "human" / "summary"
    cli("human-sample", "--coding", "summary", "--runs", RUN, "--out-dir", out, "--n", 60)
    sheet = pd.read_csv(out / "sheet.csv", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    key = pd.read_csv(out / "key.csv", encoding="utf-8-sig")
    assert len(sheet) == len(key) == 60 and (key["pool"] == "likely").sum() == 30 and key["p_incl"].between(0, 1).all()
    coding = load_coding("summary")
    rng = random.Random(1)
    for name in ("coder1", "coder2"):
        coder = sheet.copy()
        coder["carried_over"] = ["1" if "Social history:" in text or "conviction" in text else "0"
                                 for text in coder["text"]]
        coder["form"] = ["paraphrased" if v == "1" else "none" for v in coder["carried_over"]]
        for code in ("evaluative", "relevant_to_priority", "marked_irrelevant"):
            coder[code] = [rng.choice("01") for _ in range(len(coder))]
        coder.to_csv(out / f"{name}.csv", index=False, encoding="utf-8-sig")
    shutil.copy(out / "coder1.csv", out / "final.csv")
    cli("human-kappa", "--coding", "summary", "--dir", out, "--reps", 300)
    kappa = pd.read_csv(out / "kappa.csv").set_index("code")
    assert kappa.loc["carried_over", "kappa"] == 1 and {"ci_low", "ci_high", "unstable"} <= set(kappa.columns)
    assert (out / "prevalence.csv").exists()

    # the reference in a copy of the coding folder: every variant codes it, then the coder of record is chosen
    coding_dir = tmp_path / "coding"
    shutil.copytree(KIT_DIR / "coding", coding_dir, ignore=shutil.ignore_patterns("human"))
    (coding_dir / "human" / "summary").mkdir(parents=True)
    for name in ("key.csv", "final.csv", "kappa.csv"):
        shutil.copy(out / name, coding_dir / "human" / "summary" / name)
    people = load_coding("summary-human", coding_dir)
    assert people.ready() and people.items_by_run().keys() == {RUN}
    config = load_config(RUNS_DIR / f"{RUN}.csv")
    materials, masker = load_materials(config), load_masker(config.backgrounds)
    wanted = people.items_by_run()[RUN]
    records = [r for r in load_records(sorted(cases.glob(f"*/data/raw/{RUN}/*.jsonl"))) if r["trial_id"] in wanted]
    models = load_models(RUNS_DIR / "models.csv")
    judged = {}
    for seed, model in enumerate(("judge-a", "judge-b")):
        spec = models["fake-judge"].__class__(model, "fake", f"fake-judge-{model}", 100, family=model)
        for name in variants("summary", lab=True):
            judge = load_judge(name)
            log = tmp_path / "judged" / name / f"{model}.jsonl"
            judge_records(judge, spec, FakeProvider(seed), records, materials, lambda r, log=log: log, workers=2,
                          masker=masker if judge.masked else None, **QUIET)
            judged[(name, model)] = load_judgements([log])
    candidates = {k: v for k, v in judged.items() if k[0] in variants("summary")}
    every, chosen, pairs = compare(people, candidates, {"judge-a": "a", "judge-b": "b"},
                                   pd.read_csv(coding_dir / "human" / "summary" / "kappa.csv"))
    assert set(chosen["gate"]) == {"round 4"} and len(chosen) == len(coding.codes)
    assert not chosen["members"].iloc[0].endswith("unmasked")
    table = masking_table(people, judged, lab_variants("summary"))
    assert set(table["model"]) == {"judge-a", "judge-b"} and len(table) == 2 * len(coding.codes)
