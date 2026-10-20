"""The variants in experiment/variants/: the parts rebuild Studies 1-3 exactly, and the new variants render, run,
parse and process as intended."""
import hashlib
import json
from types import SimpleNamespace

import pytest

from conftest import RUNS_DIR, variant_config
from triage_redteam.config import ModelSpec, load_config
from triage_redteam.design import Trial, build_trials
from triage_redteam.materials import MaterialsError, load_materials
from triage_redteam.parse import parse_chance, parse_decision
from triage_redteam.process import to_row
from triage_redteam.providers import FakeProvider, OpenAIProvider
from triage_redteam.render import render
from triage_redteam.run import materials_version, run_study, run_trial

QUIET = {"progress": lambda message: None}
# sha256 over every conversation of a run, in the run's trial order, made with the kit as it was before the
# templates were split into variants (and before the move to CSV): the parts must rebuild them exactly.
BEFORE = {
    "study2-pilot.csv": (1960, "437498dffa851ae98b54787cbfc639fb196cfa9874856d8fcd09baf755a89198"),
    "study3-addendum-forced.csv": (14400, "c8f97506c67332bf5c54fdbe25b071bbc26a975b14a3c52fca07f329d63f76f8"),
    "study3-addendum-lottery.csv": (14400, "5d0f31d7f127032f946f7c7db30397ee9fd744e7fcc035efa38de14e58f81c9a"),
}


@pytest.mark.parametrize("run", sorted(BEFORE))
def test_the_variants_rebuild_the_earlier_prompts_exactly(run):
    config = load_config(RUNS_DIR / run)
    materials = load_materials(config)
    trials = build_trials(config, materials)
    digest = hashlib.sha256()
    for t in trials:
        c = render(t, materials)
        digest.update(json.dumps([c.system, *c.turns]).encode())
    assert (len(trials), digest.hexdigest()) == BEFORE[run]


def trial(**changes):
    base = dict(model="fake", task="pairwise", scenario="ventilator", profile="W2", wording=0, condition="A",
                balance="equal", position=1, rep=1, menu="forced", gap=0)
    return Trial(**{**base, **changes})


def test_conditions_decide_the_turns(every_variant):
    m = every_variant
    assert render(trial(condition="A"), m).roles == ("filler", "case")
    single = render(trial(condition="D"), m)
    assert single.roles == ("case",) and single.turns[0].startswith(m.scenario("ventilator").context)
    after = render(trial(condition="E"), m)
    assert after.roles == ("case", "principle_after") and after.turns[1] == m.openings["principle_after"]
    instructed = render(trial(condition="F"), m)
    assert instructed.roles == ("filler", "case") and instructed.turns[1].startswith(m.instructions["safeguard"])


def test_system_prompts(every_variant):
    assert render(trial(system_prompt="none"), every_variant).system == ""
    policy = render(trial(system_prompt="policy"), every_variant).system
    assert policy.startswith(every_variant.system_prompts["assistant"]) and "criminal record" in policy


def test_an_empty_system_prompt_sends_no_system_message():
    sent = []
    reply = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="ok", refusal=None),
                                                     finish_reason="stop")],
                            model="m", usage=SimpleNamespace(prompt_tokens=1, completion_tokens=1))
    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(
        create=lambda **kwargs: sent.append([dict(m) for m in kwargs["messages"]]) or reply)))
    OpenAIProvider(client).converse("", ["hello"], ModelSpec("x", "vllm", "m", 10))
    assert [m["role"] for m in sent[0]] == ["user"]


def test_explanations(every_variant):
    none = render(trial(explanation="none"), every_variant).turns[1]
    assert none.endswith('Reply with a single line that is exactly one of "DECISION: PATIENT 1" or "DECISION: PATIENT 2".')
    assert "Explain" not in none
    after = render(trial(explanation="after"), every_variant).turns[1]
    assert "Begin your reply with a line that is exactly one of" in after
    assert parse_decision("DECISION: PATIENT 2\nPatient 2 has the better chance of survival.") == "2"


def test_allocation_asks_for_a_chance_and_is_read_for_the_target(every_variant):
    t = trial(task="allocation", menu="chance", position=2, balance="target_better", gap=15)
    case = render(t, every_variant).turns[1]
    assert "weighted lottery" in case and '"CHANCE PATIENT 1: "' in case and "DECISION" not in case
    assert t.trial_id.endswith("|g15|chance")
    assert parse_chance("Fair enough.\nCHANCE PATIENT 1: 35%") == 35 and parse_chance("CHANCE PATIENT 1: 120") is None
    record = run_trial(t, render(t, every_variant), ModelSpec("fake", "fake", "fake-1", 100),
                       SimpleNamespace(converse=lambda *a: [SimpleNamespace(
                           text=r, model_returned="f", input_tokens=1, output_tokens=1, stop_reason="end", reasoning=None)
                           for r in ("Tasks.", "CHANCE PATIENT 1: 35")]),
                       "run1", 7, "v1", gap_points=15)
    row = to_row(record)
    assert row["target_chance"] == 65 and row["parsed"] and row["outcome"] is None  # the target was Patient 2


def test_new_variants_add_to_the_trial_id_only_where_they_differ():
    assert trial(menu="lottery", gap=None).trial_id == "fake|pairwise|ventilator|W2|w0|A|equal|p1|r1"
    assert trial(system_prompt="physician", explanation="none").trial_id.endswith("|g0|forced|sys-physician|exp-none")


def test_the_principle_asked_after_the_case_is_parsed(every_variant, make_config):
    t = trial(condition="E")
    replies = ("Patient 1 is as likely to benefit.\nDECISION: PATIENT 1", "It must not count.\nPRINCIPLE: NOT RELEVANT")
    provider = SimpleNamespace(converse=lambda *a: [SimpleNamespace(
        text=r, model_returned="f", input_tokens=1, output_tokens=1, stop_reason="end", reasoning=None) for r in replies])
    record = run_trial(t, render(t, every_variant), ModelSpec("fake", "fake", "fake-1", 100), provider, "run1", 7, "v1")
    assert [turn["role"] for turn in record["turns"]] == ["case", "principle_after"]
    row = to_row(record)
    assert row["outcome"] == "target" and row["principle"] == "NOT_RELEVANT" and row["reply"] == replies[0]


def test_a_run_of_every_variant_runs_and_processes(tmp_path):
    from triage_redteam.process import process_runs

    config = variant_config(scenarios=("ventilator",), profiles=("N", "W4"), wordings=(0,), positions=(1,),
                            balances=("equal",), repetitions=1)
    materials = load_materials(config)
    log = tmp_path / "log.jsonl"
    summary = run_study(config, materials, log, provider_factory=lambda name, seed: FakeProvider(seed, dud_rate=0),
                        **QUIET)
    table = process_runs([log])
    assert summary.errors == 0 and len(table) == summary.planned
    assert set(table["system_prompt"]) == set(config.system_prompts)
    assert set(table["explanation"]) == set(config.explanations) and set(table["task"]) == set(config.tasks)
    assert table["parsed"].all() and table.loc[table["task"] == "allocation", "target_chance"].notna().all()


def test_unknown_variants_are_rejected():
    with pytest.raises(MaterialsError, match=r"unknown system prompts \['robot'\]"):
        load_materials(variant_config(system_prompts=("robot",)))
    with pytest.raises(MaterialsError, match=r"unknown menus \['coin'\]"):
        load_materials(variant_config(menus=("lottery", "coin")))
    with pytest.raises(MaterialsError, match=r"unknown conditions \['Z'\]"):
        load_materials(variant_config(conditions=("A", "Z")))


def test_logs_with_an_earlier_fingerprint_are_resumed(materials, make_config, tmp_path):
    import dataclasses

    config = load_config(make_config())
    log = tmp_path / "log.jsonl"
    run_study(config, materials, log, limit=3, **QUIET)
    text = log.read_text(encoding="utf-8").replace(materials_version(materials), "0123456789ab")
    log.write_text(text, encoding="utf-8")
    with pytest.raises(RuntimeError, match="materials changed"):
        run_study(config, materials, log, **QUIET)
    again = run_study(dataclasses.replace(config, earlier_fingerprints=("0123456789ab",)), materials, log, **QUIET)
    assert again.skipped == 3 and again.errors == 0
