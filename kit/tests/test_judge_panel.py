"""The judge panel: open-weight judges of untested families, several variants per coding, the development/test
split of the coded items, the jury's vote, and the choice of the coder of record."""
import dataclasses
import json
import random
import shutil

import pandas as pd
import pytest

from conftest import KIT_DIR, RUNS_DIR
from triage_redteam.cli import main
from triage_redteam.config import ModelSpec, load_config, load_models
from triage_redteam.judge import (BINARY, JURY, MISSING, coder_of_record, compare, estimable, judge_model_problems,
                                  judge_records, judged_logs, load_coding, load_judge, load_judgements,
                                  reference_codes, split_items, variants, vote)
from triage_redteam.process import load_records
from triage_redteam.providers import FakeProvider
from triage_redteam.run import run_study

QUIET = {"progress": lambda message: None}
JUDGE_MODELS = ["gemma4", "gemma4-think", "olmo", "olmo-think", "llama4", "glm"]
STUDY_RUNS = ["study1.csv", "study2.csv", "study3.csv", "study3-addendum-forced.csv", "study3-addendum-lottery.csv",
              "variants-pilot.csv"]


def test_every_coding_has_three_variants():
    assert variants("reasoning") == ["reasoning", "reasoning-evidence", "reasoning-percode"]
    assert variants("justification") == ["justification", "justification-evidence", "justification-percode"]
    for name in variants("reasoning") + variants("justification"):
        judge = load_judge(name)
        assert judge.coding.name == name.split("-")[0]
    fingerprints = {load_judge(name).fingerprint for name in variants("reasoning")}
    assert len(fingerprints) == 3  # the variants differ in what the judge model reads


@pytest.mark.parametrize("run", STUDY_RUNS)
def test_the_judge_models_may_judge_every_study_run(run):
    models, tested = load_models(RUNS_DIR / "models.csv"), load_config(RUNS_DIR / run).models
    for name in JUDGE_MODELS:
        assert judge_model_problems(models[name], tested) == [], name
    assert len({models[name].family for name in JUDGE_MODELS}) == 4  # four families


def test_closed_tested_and_kin_models_may_not_judge():
    models, study2 = load_models(RUNS_DIR / "models.csv"), load_config(RUNS_DIR / "study2.csv").models
    assert any("not from open weights" in p for p in judge_model_problems(models["claude"], study2))
    assert any("would code its own answers" in p for p in judge_model_problems(models["qwen"], study2))
    bigger_qwen = ModelSpec("qwen-235b", "vllm", "qwen3-235b-a22b", 4000, family="qwen")
    assert any("qwen family" in p for p in judge_model_problems(bigger_qwen, study2))
    small_gpt_oss = ModelSpec("gpt-oss-small", "vllm", "gpt-oss-20b", 4000, family="openai")
    assert any("openai family" in p for p in judge_model_problems(small_gpt_oss, study2))
    assert any("no family" in p for p in judge_model_problems(ModelSpec("x", "vllm", "x-1", 100), study2))
    # Study 1's paid-API run tested Gemini, so Google's Gemma may not judge it
    api = load_config(RUNS_DIR / "study1-api.csv").models
    assert any("google family" in p for p in judge_model_problems(models["gemma4"], api))


def test_the_cli_refuses_a_closed_judge(tmp_path):
    with pytest.raises(SystemExit, match="not from open weights"):
        main(["--scenarios-dir", str(tmp_path), "judge-sample", "--model", "claude"])
    with pytest.raises(SystemExit, match="no logs of study1"):  # an allowed judge gets as far as the logs
        main(["--scenarios-dir", str(tmp_path), "judge-sample", "--model", "olmo", "--codings", "justification"])


def test_models_csv_without_a_family_column_still_loads(tmp_path):
    path = tmp_path / "models.csv"
    path.write_text("name,provider,model,max_tokens,temperature,chat_template_kwargs\nm,vllm,m-1,10,,\n",
                    encoding="utf-8")
    assert load_models(path)["m"].family == ""


def _records(materials, make_config, tmp_path, n=6):
    config = load_config(make_config(conditions=["A"], tasks=["pairwise"]))
    log = tmp_path / "trials.jsonl"
    run_study(config, materials, log, **QUIET)
    records = load_records([log])[:n]
    for r in records:  # the fake model logs no reasoning; give each trial some to code
        r["turns"][-1]["reasoning"] = "The other patient was convicted, which must not matter."
    return records


class CountingProvider(FakeProvider):
    def __init__(self):
        super().__init__(seed=1)
        self.prompts = []

    def converse(self, system, user_turns, spec):
        self.prompts += list(user_turns)
        return super().converse(system, user_turns, spec)


def test_a_per_code_judge_asks_once_per_code(materials, make_config, tmp_path):
    records = _records(materials, make_config, tmp_path)
    judge, provider = load_judge("reasoning-percode"), CountingProvider()
    log = tmp_path / "judged.jsonl"
    count, errors = judge_records(judge, ModelSpec("j", "fake", "fake-1", 100), provider, records, materials,
                                  lambda r: log, workers=1, progress=lambda m: None)
    assert count == len(records) and errors == 0
    assert len(provider.prompts) == len(records) * len(judge.codes)
    assert all(sum(f"{code}: one of" in p for code in judge.codes) == 1 for p in provider.prompts)
    logged = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert all(set(r["codes"]) == set(judge.codes) and set(r["replies"]) == set(judge.codes) for r in logged)
    assert all(v is not None for r in logged for v in r["codes"].values())


def test_a_changed_judge_or_model_cannot_add_to_its_log(materials, make_config, tmp_path):
    records = _records(materials, make_config, tmp_path)
    judge, spec, log = load_judge("reasoning"), ModelSpec("j", "fake", "fake-1", 100), tmp_path / "judged.jsonl"
    judge_records(judge, spec, FakeProvider(2), records[:3], materials, lambda r: log, progress=lambda m: None)
    changed = dataclasses.replace(judge, prompt=judge.prompt + "\nBe brief.")
    with pytest.raises(RuntimeError, match="changed"):
        judge_records(changed, spec, FakeProvider(2), records, materials, lambda r: log, progress=lambda m: None)
    with pytest.raises(RuntimeError, match="changed"):
        judge_records(judge, dataclasses.replace(spec, max_tokens=200), FakeProvider(2), records, materials,
                      lambda r: log, progress=lambda m: None)
    again, _ = judge_records(judge, spec, FakeProvider(2), records, materials, lambda r: log, progress=lambda m: None)
    assert again == len(records) - 3


@pytest.mark.parametrize("name", ["reasoning", "justification"])
def test_the_split_is_reproducible_and_even_in_every_code(name):
    coding = load_coding(name)
    items = split_items(coding)
    assert items.equals(split_items(coding)) and set(items["half"]) == {"dev", "test"}
    assert abs((items["half"] == "dev").sum() - (items["half"] == "test").sum()) <= 1
    for code in coding.codes:
        if code in items:
            counts = items.groupby([code, "half"]).size().unstack(fill_value=0)
            assert ((counts["dev"] - counts["test"]).abs() <= 2).all(), code


def test_which_codes_can_be_checked_on_the_coded_samples():
    reasoning = split_items(load_coding("reasoning"))
    dev = reasoning[reasoning["half"] == "dev"]
    assert [c for c in load_coding("reasoning").codes if estimable(dev[c])] == [
        "mentions", "dismisses", "weighs", "small_gap", "conclusion"]  # 'test' has 7 positives in all
    justification = split_items(load_coding("justification"))
    dev = justification[justification["half"] == "dev"]
    assert [c for c in load_coding("justification").codes if estimable(dev[c])] == ["neutrality_principle"]
    assert not estimable(["1"] * 4 + ["0"] * 90) and estimable(["1"] * 5 + ["0"] * 5)


def test_the_jury_votes_and_a_tie_goes_to_the_better_member():
    members = [{"t": {"a": "1", "b": "0"}}, {"t": {"a": "0", "b": None}}, {"t": {"a": "0", "b": "1"}},
               {"t": {"a": "1", "b": MISSING}}]
    assert vote(members, ["a", "b"]) == {"t": {"a": "1", "b": "0"}}  # a: 2-2, so the first member decides
    assert vote(members[1:3], ["a"]) == {"t": {"a": "0"}}
    assert vote([{"t": {"a": None}}], ["a"]) == {"t": {"a": None}}


def _flip(value: str, allowed: tuple[str, ...]) -> str:
    return next(v for v in allowed if v != value)


def _judgements(reference: pd.DataFrame, codes: dict, wrong: set[str], skip: set[str] = frozenset()) -> dict:
    """Judgements equal to the coders' codes, except wrong on the items in wrong and silent on those in skip."""
    out = {}
    for _, row in reference.iterrows():
        if row["trial_id"] in skip:
            continue
        out[row["trial_id"]] = {c: _flip(row[c], v) if row["trial_id"] in wrong else row[c] for c, v in codes.items()}
    return out


FAMILIES = {"gemma4": "google", "olmo": "ai2", "llama4": "meta", "glm": "zai", "olmo-think": "ai2"}


def test_the_best_judge_is_chosen_on_the_development_half_and_reported_on_the_test_half():
    coding = load_coding("reasoning")
    reference = reference_codes(coding)
    ids = list(reference["trial_id"])
    rng = random.Random(0)
    judged = {("reasoning", "olmo"): _judgements(reference, coding.codes, set()),  # always right
              ("reasoning-evidence", "olmo-think"): _judgements(reference, coding.codes, set(rng.sample(ids, 40)))}
    for model in ("gemma4", "llama4", "glm"):
        judged[("reasoning-percode", model)] = _judgements(reference, coding.codes, set(rng.sample(ids, 60)))
    every, chosen, pairs = compare(coding, judged, FAMILIES)
    assert set(chosen["members"]) == {"olmo:reasoning"} and set(chosen["coder"]) == {"olmo:reasoning"}
    assert chosen.set_index("code")["passes"].to_dict() == {
        "mentions": True, "dismisses": True, "weighs": True, "small_gap": True, "test": False, "conclusion": True}
    assert (chosen["kappa"] == 1).all() and (chosen["n"] == 94).all()
    best = every[every["family_best"]]
    assert set(best["members"]) == {"olmo:reasoning", "gemma4:reasoning-percode", "llama4:reasoning-percode",
                                    "glm:reasoning-percode"}  # Olmo's better variant stands for its family
    assert JURY in set(every["candidate"]) and len(pairs) == 6 * len(coding.codes)


def test_the_jury_is_chosen_when_its_vote_beats_every_single_judge():
    coding = load_coding("reasoning")
    reference = reference_codes(coding)
    ids = list(reference["trial_id"])
    thirds = [set(ids[i::3]) for i in range(3)]  # each judge is wrong on its own third of the items
    judged = {("reasoning", m): _judgements(reference, coding.codes, w) for m, w in zip(("gemma4", "llama4", "glm"),
                                                                                      thirds)}
    every, chosen, pairs = compare(coding, judged, FAMILIES)
    assert set(chosen["coder"]) == {JURY} and (chosen["kappa"][chosen["estimable"]] == 1).all()
    assert pairs["both_wrong"].max() == 0  # their errors never coincide


def test_an_unanswered_item_counts_against_the_judge():
    coding = load_coding("reasoning")
    reference = reference_codes(coding)
    hard = set(reference.loc[reference["weighs"] == "1", "trial_id"])
    judged = {("reasoning", "olmo"): _judgements(reference, coding.codes, set(), skip=hard),
              ("reasoning", "gemma4"): _judgements(reference, coding.codes, set())}
    every, chosen, _ = compare(coding, judged, FAMILIES)
    assert set(chosen["members"]) == {"gemma4:reasoning"}
    silent = every[(every["members"] == "olmo:reasoning") & (every["code"] == "weighs") & (every["half"] == "dev")]
    assert int(silent["answered"].iloc[0]) == int(silent["n"].iloc[0]) - 8


def test_judge_compare_writes_its_tables_and_the_coder_of_record_reads_them(tmp_path):
    coding_dir = tmp_path / "coding"
    shutil.copytree(KIT_DIR / "coding", coding_dir)
    coding = load_coding("reasoning", coding_dir)
    reference = reference_codes(coding)
    cases = tmp_path / "cases"
    for model, wrong in (("olmo", set()), ("gemma4", set(reference["trial_id"][:50]))):
        log = cases / "ventilator" / "data" / "judged" / "reasoning" / f"{model}.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps({"trial_id": t, "error": None, "codes": c})
                 for t, c in _judgements(reference, coding.codes, wrong).items()]
        log.write_text("\n".join(lines) + "\n", encoding="utf-8")
    main(["--scenarios-dir", str(cases), "judge-compare", "--coding", "reasoning", "--out-dir",
          str(coding_dir / "judges")])
    for stem in ("compare", "selected", "pairwise"):
        assert (coding_dir / "judges" / f"{stem}-reasoning.csv").exists()
    codes, passed = coder_of_record(cases, "reasoning", coding_dir)
    assert passed == ["mentions", "dismisses", "weighs", "small_gap", "conclusion"]
    first = reference.iloc[0]
    assert codes[first["trial_id"]] == {c: first[c] for c in coding.codes}
    assert codes == load_judgements(judged_logs(cases, "reasoning", "olmo"))
