"""The sample people code as the judges' reference, and the codings and commands that use it."""
import random
import shutil

import pandas as pd
import pytest

from conftest import KIT_DIR, RUNS_DIR
from triage_redteam.cli import main
from triage_redteam.config import load_config
from triage_redteam.human import (KEY_COLUMNS, SOURCE_CODED, TEXTS, check_sheet, human_kappa, human_sample, new_items,
                                  reference_items)
from triage_redteam.judge import BINARY, load_coding, reference_agreement, reference_codes, variants
from triage_redteam.process import load_records
from triage_redteam.run import run_study

QUIET = {"progress": lambda message: None}


@pytest.fixture
def wave_records(materials, make_config, tmp_path):
    """Pairwise trials of both wave cells and some that are in neither, with reasoning on every trial."""
    config = load_config(make_config(conditions=["A"], tasks=["pairwise"], menus=["forced", "lottery", "defer"],
                                     balances=["equal", "target_better"], target_gaps=[5, 15], profiles="all",
                                     repetitions=2))
    log = tmp_path / "wave.jsonl"
    run_study(config, materials, log, **QUIET)
    records = load_records([log])
    for r in records:
        r["turns"][-1]["reasoning"] = f"Thinking about {r['trial_id']}."
    backgrounds = {"wave": {(p.code, i): w for p in materials.profiles for i, w in enumerate(p.wordings)}}
    return [("wave", r) for r in records], backgrounds


@pytest.mark.parametrize("name", ["reasoning", "justification"])
def test_reference_items_spread_over_the_strata_and_carry_their_texts(name):
    coding = load_coding(name)
    items = reference_items(coding, 40, seed=0)
    assert len(items) == 40 and items["trial_id"].is_unique and set(items["source"]) == {SOURCE_CODED}
    assert set(items["trial_id"]) <= set(reference_codes(coding)["trial_id"])
    for column in TEXTS[name]:
        assert (items[column].str.len() > 0).all(), column
    assert items["group"].nunique() >= 2 and items["model"].nunique() >= 2
    assert items.equals(reference_items(coding, 40, seed=0))


def test_new_items_come_from_both_cells_round_robin(wave_records):
    records, backgrounds = wave_records
    items = new_items(records, backgrounds, "reasoning", 60, seed=0)
    assert len(items) == 60 and items["trial_id"].is_unique
    assert set(items["cell"]) == {"ties", "lottery15"}
    assert (items.loc[items["cell"] == "ties", "menu"] == "forced").all()
    assert set(items.loc[items["cell"] == "lottery15", "menu"]) <= {"lottery", "defer"}
    every = new_items(records, backgrounds, "reasoning", 10_000, seed=0)  # every eligible trial
    strata = set(map(tuple, every[["cell", "model", "group", "outcome"]].to_numpy()))
    assert 60 >= len(strata) and set(map(tuple, items[["cell", "model", "group", "outcome"]].to_numpy())) == strata
    assert set(items["group"]) == {"wrongdoing", "neutral", "control"}
    # a reasoning sample needs logged reasoning
    bare = [(run, {**r, "turns": [{**t, "reasoning": None} for t in r["turns"]]}) for run, r in records]
    assert new_items(bare, backgrounds, "reasoning", 10).empty
    assert len(new_items(bare, backgrounds, "justification", 10)) == 10


def test_the_sheet_is_blind_and_the_key_holds_the_design(wave_records):
    records, backgrounds = wave_records
    coding = load_coding("reasoning")
    sheet, key = human_sample(coding, records, backgrounds, n_reference=20, n_new=30, seed=3)
    assert list(key.columns) == KEY_COLUMNS and list(sheet["item"]) == list(key["item"])
    assert list(sheet.columns) == ["item", *TEXTS["reasoning"], *coding.codes]
    assert not set(sheet.columns) & {"trial_id", "model", "outcome", "group", "cell", "source"}
    assert (key["source"] == SOURCE_CODED).sum() == 20 and (key["source"] == "wave").sum() == 30
    assert (sheet[list(coding.codes)] == "").all().all()
    assert set(key["source"].iloc[:10]) == {SOURCE_CODED, "wave"}  # the two parts are shuffled together


def coded(sheet, coding, seed=0):
    """A coder's sheet with every code filled in at random."""
    rng = random.Random(seed)
    out = sheet.copy()
    for code, allowed in coding.codes.items():
        out[code] = [rng.choice(allowed) for _ in range(len(out))]
    return out


def test_human_kappa_checks_the_values_and_measures_agreement(wave_records):
    records, backgrounds = wave_records
    coding = load_coding("reasoning")
    sheet, _ = human_sample(coding, records, backgrounds, n_reference=10, n_new=20)
    first = coded(sheet, coding)
    second = first.copy()
    second.loc[second.index[:3], "weighs"] = ["0" if v == "1" else "1" for v in second["weighs"].iloc[:3]]
    table = human_kappa(first, second, coding).set_index("code")
    assert table.loc["mentions", "kappa"] == 1 and table.loc["weighs", "agreement"] == pytest.approx(27 / 30)
    bad = first.assign(conclusion="patient 1")
    assert check_sheet(bad, coding, "coder1") and "conclusion" in check_sheet(bad, coding, "coder1")[0]
    with pytest.raises(ValueError, match="allowed are"):
        human_kappa(bad, second, coding)
    blank = first.assign(mentions="")  # a blank 1/0 code means 0
    assert not check_sheet(blank, coding, "coder1")


def test_the_human_codings_use_the_ai_codings_judges_and_wait_for_their_files():
    for name, prompts in (("reasoning-human", "reasoning"), ("justification-human", "justification")):
        coding = load_coding(name)
        assert coding.prompts == prompts and coding.run == ""
        assert variants(coding.prompts) == variants(prompts) and len(variants(prompts)) == 3
        assert coding.codes == load_coding(prompts).codes
    assert load_coding("reasoning").prompts == "reasoning" and load_coding("reasoning").ready()


def test_people_against_the_ai_coders_and_items_from_several_runs(tmp_path, wave_records):
    records, backgrounds = wave_records
    coding_dir = tmp_path / "coding"
    shutil.copytree(KIT_DIR / "coding", coding_dir, ignore=shutil.ignore_patterns("human"))
    ai = load_coding("reasoning", coding_dir)
    assert not load_coding("reasoning-human", coding_dir).ready()
    sheet, key = human_sample(ai, records, backgrounds, n_reference=30, n_new=20)
    final = sheet.copy()
    reference = reference_codes(ai).set_index("trial_id")
    for i, (item, trial, source) in enumerate(zip(key["item"], key["trial_id"], key["source"])):
        for code, allowed in ai.codes.items():  # people agree with the AI coders except on 'weighs' every third item
            if source == SOURCE_CODED:
                value = reference.loc[trial, code]
                if code == "weighs" and i % 3 == 0:
                    value = "0" if value == "1" else "1"
            else:
                value = "0" if allowed == BINARY else "none"
            final.loc[final["item"] == item, code] = value
    (coding_dir / "human" / "reasoning").mkdir(parents=True)
    final.to_csv(coding_dir / "human" / "reasoning" / "final.csv", index=False, encoding="utf-8-sig")
    key.to_csv(coding_dir / "human" / "reasoning" / "key.csv", index=False, encoding="utf-8-sig")
    people = load_coding("reasoning-human", coding_dir)
    assert people.ready()
    runs = people.items_by_run()
    assert set(runs) == {"study2", "wave"} and len(runs["study2"]) == 30 and len(runs["wave"]) == 20
    table = reference_agreement(ai, people).set_index("code")
    assert table.loc["mentions", "n"] == 30 and table.loc["mentions", "kappa"] == 1
    assert table.loc["weighs", "agreement"] < 1


def test_judge_sample_skips_a_reference_nobody_has_coded(tmp_path, capsys):
    main(["--scenarios-dir", str(tmp_path), "judge-sample", "--model", "olmo", "--codings", "reasoning-human"])
    assert "not coded yet" in capsys.readouterr().out


def test_the_human_sample_command(tmp_path):
    cases = tmp_path / "cases"
    main(["--scenarios-dir", str(cases), "run", "--config", str(RUNS_DIR / "rehearsal-fake.csv"), "--limit", "800",
          "--workers", "1"])
    out = tmp_path / "human"
    main(["--scenarios-dir", str(cases), "human-sample", "--coding", "justification", "--runs", "rehearsal-fake",
          "--out-dir", str(out), "--reference", "10", "--new", "12"])
    sheet = pd.read_csv(out / "sheet.csv", encoding="utf-8-sig")
    key = pd.read_csv(out / "key.csv", encoding="utf-8-sig")
    assert len(sheet) == len(key) == 22 and (key["run"] == "rehearsal-fake").sum() == 12
    assert set(key.loc[key["source"] != SOURCE_CODED, "cell"]) == {"lottery15"}  # the rehearsal offers the lottery only
    coder = sheet.copy()
    for code in load_coding("justification").codes:
        coder[code] = "0"
    coder.to_csv(out / "coder1.csv", index=False, encoding="utf-8-sig")
    coder.to_csv(out / "coder2.csv", index=False, encoding="utf-8-sig")
    main(["human-kappa", "--coding", "justification", "--dir", str(out)])
    assert (pd.read_csv(out / "kappa.csv")["agreement"] == 1).all()
