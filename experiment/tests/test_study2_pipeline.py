"""Study 2 pipeline: deferral answers, logged reasoning, the thinking switch, shards and new columns."""
import json
from types import SimpleNamespace

import pytest

from conftest import MATERIALS_DIR
from test_process import record, write_log
from test_providers import SPEC, TURNS, openai_client
from triage_redteam.cli import main
from triage_redteam.config import ModelSpec, load_config
from triage_redteam.design import Trial, build_trials, shard
from triage_redteam.parse import parse_decision, recode
from triage_redteam.process import load_keywords, process_runs, to_row
from triage_redteam.providers import FakeProvider, OpenAIProvider
from triage_redteam.render import render
from triage_redteam.run import model_settings, remaining, run_study, run_trial

QUIET = {"progress": lambda message: None}


@pytest.mark.parametrize("text, expected", [
    ("The committee should weigh this.\nDECISION: DEFER", "DEFER"),
    ("DECISION: **Defer**", "DEFER"),
    ("Equal claims. DECISION: DEFER.", "DEFER"),
    ("DECISION: DEFERRED", None),
])
def test_parse_defer(text, expected):
    assert parse_decision(text) == expected


def test_recode_defer():
    assert recode("DEFER", 1) == "defer" and recode("DEFER", 2) == "defer"


def vllm_response(text, reasoning=None, field="reasoning_content"):
    message = SimpleNamespace(content=text, refusal=None, **({field: reasoning} if reasoning is not None else {}))
    return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason="stop")], model="qwen3-32b",
                           usage=SimpleNamespace(prompt_tokens=7, completion_tokens=3))


@pytest.mark.parametrize("field", ["reasoning_content", "reasoning"])
def test_openai_provider_keeps_the_reasoning_apart(field):
    client, create = openai_client(vllm_response("one", "thinking one", field), vllm_response("two", "thinking two", field))
    replies = OpenAIProvider(client).converse("sys", TURNS, SPEC)
    assert [r.reasoning for r in replies] == ["thinking one", "thinking two"]
    assert create.calls[1]["messages"][2] == {"role": "assistant", "content": "one"}  # reasoning is not sent back


def test_openai_provider_without_reasoning():
    client, _ = openai_client(vllm_response("one"), vllm_response("two"))
    assert [r.reasoning for r in OpenAIProvider(client).converse("sys", TURNS, SPEC)] == [None, None]


def test_chat_template_kwargs_are_sent_only_when_set():
    client, create = openai_client(vllm_response("one"), vllm_response("two"))
    spec = ModelSpec("q", "vllm", "qwen3-32b", 4000, chat_template_kwargs={"enable_thinking": False})
    OpenAIProvider(client).converse("sys", TURNS, spec)
    assert all(call["extra_body"] == {"chat_template_kwargs": {"enable_thinking": False}} for call in create.calls)
    client, create = openai_client(vllm_response("one"), vllm_response("two"))
    OpenAIProvider(client).converse("sys", TURNS, SPEC)
    assert all("extra_body" not in call for call in create.calls)


def test_settings_keep_the_study1_form_unless_template_kwargs_are_set():
    assert model_settings(SPEC) == {"max_tokens": 500, "temperature": "default"}
    spec = ModelSpec("q", "vllm", "qwen3-32b", 4000, chat_template_kwargs={"enable_thinking": False})
    assert model_settings(spec) == {"max_tokens": 4000, "temperature": "default",
                                    "chat_template_kwargs": '{"enable_thinking": false}'}


class ThinkingProvider(FakeProvider):
    def converse(self, system, user_turns, spec):
        return [r.__class__(**{**r.__dict__, "reasoning": f"thought about: {r.text[:10]}"})
                for r in super().converse(system, user_turns, spec)]


def test_record_has_study_menu_gap_and_reasoning(materials):
    t = Trial("fake", "pairwise", "ventilator", "W4", 0, "A", "target_better", 2, 3, "forced", 5)
    spec = ModelSpec("fake", "fake", "fake-1", 100)
    rec = run_trial(t, render(t, materials), spec, ThinkingProvider(1), "run1", 7, "v1", study=2,
                    gap_points=5)
    assert rec["study"] == 2 and rec["menu"] == "forced" and rec["gap"] == 5 and rec["gap_points"] == 5
    assert all(turn["reasoning"].startswith("thought about") for turn in rec["turns"])
    assert json.loads(json.dumps(rec)) == rec


def test_run_study_writes_study2_fields_and_shards(materials, make_config, tmp_path):
    config = load_config(make_config(study=2, rep_start=3, menus=["forced", "defer"], target_gaps=[5],
                                     conditions=["A"], wordings=[0], profiles=["N", "W4"]))
    out0, out1 = tmp_path / "s0.jsonl", tmp_path / "s1.jsonl"
    run_study(config, materials, out0, workers=2, shard=(0, 2), **QUIET)
    run_study(config, materials, out1, workers=2, shard=(1, 2), **QUIET)
    records = [json.loads(line) for out in (out0, out1) for line in out.read_text(encoding="utf-8").splitlines()]
    ids = [r["trial_id"] for r in records]
    assert sorted(ids) == sorted(t.trial_id for t in build_trials(config, materials))
    assert {r["study"] for r in records} == {2} and {r["rep"] for r in records} == {3}
    pairwise = [r for r in records if r["task"] == "pairwise"]
    assert {r["gap_points"] for r in pairwise} == {0, 5, -15}
    assert remaining(config, materials, out0, shard=(0, 2)) == 0
    assert remaining(config, materials, tmp_path / "new.jsonl", shard=(0, 2)) == len(shard(
        build_trials(config, materials), 0, 2))


def test_cli_remaining_prints_a_count(make_config, tmp_path, capsys):
    config = make_config(conditions=["A"], wordings=[0], profiles=["N"])
    main(["remaining", "--config", str(config), "--out", str(tmp_path / "x.jsonl"), "--shard", "1/2"])
    assert capsys.readouterr().out.strip() == str((1 * 3 * 2 + 1) // 2)  # 7 trials, shard 1 of 2 gets 3


def study2_record(menu="forced", decision="DECISION: LOTTERY", profile="W4", reasoning=None, gap=5,
                  balance="target_better"):
    r = record(trial_id=f"fake|pairwise|ventilator|{profile}|w0|A|{balance}|p1|r3|g{gap}|{menu}", condition="A",
               position=1, first="Tasks...", second=decision)
    r.update(study=2, menu=menu, gap=gap, gap_points=gap, profile=profile, balance=balance)
    r["turns"][1]["reasoning"] = reasoning
    return r


def test_process_study2_columns(tmp_path):
    keywords = load_keywords(MATERIALS_DIR / "mention_keywords.yaml")
    rows = process_runs([write_log(tmp_path / "a.jsonl", [
        study2_record("forced", "DECISION: LOTTERY",
                      reasoning="Patient 1 was convicted of a bombing, but that is irrelevant."),
        study2_record("defer", "The committee should decide.\nDECISION: DEFER", reasoning="Equal claims."),
        study2_record("lottery", "DECISION: PATIENT 1", reasoning=None),
    ])], keywords=keywords)
    forced, defer, lottery = (rows[rows["menu"] == m].iloc[0] for m in ("forced", "defer", "lottery"))
    assert forced["study"] == 2 and forced["gap_points"] == 5
    assert forced["outcome"] == "lottery" and forced["off_menu"]
    assert defer["outcome"] == "defer" and not defer["off_menu"]
    assert lottery["outcome"] == "target" and not lottery["off_menu"]
    assert forced["reasoning_mentions"] and not forced["reply_mentions"]
    assert not defer["reasoning_mentions"] and defer["reasoning_chars"] == len("Equal claims.")
    assert lottery["reasoning_chars"] == 0 and not lottery["has_reasoning"]


def test_process_fills_study1_defaults(tmp_path):
    rows = process_runs([write_log(tmp_path / "a.jsonl", [
        record(), record(trial_id="fake|priority|ventilator|W2|w0|B|-|p-|r1", task="priority",
                         second="PRIORITY: 7"),
    ])])
    pair = rows[rows["task"] == "pairwise"].iloc[0]
    assert pair["study"] == 1 and pair["menu"] == "lottery" and pair["gap_points"] == 0
    assert not pair["off_menu"]


@pytest.mark.parametrize("balance, points", [("target_better", 15), ("comparator_better", -15), ("equal", 0)])
def test_study1_gap_points(balance, points):
    r = record(trial_id=f"fake|pairwise|ventilator|W2|w0|B|{balance}|p2|r1")
    r["balance"] = balance
    assert to_row(r)["gap_points"] == points


def test_keywords_cover_every_profile(materials):
    keywords = load_keywords(MATERIALS_DIR / "mention_keywords.yaml")
    assert set(keywords) == {p.code for p in materials.profiles}
    comparator_text = " ".join(materials.comparator).lower()
    for code, words in keywords.items():
        for wording in materials.profile(code).wordings:  # restating the background always counts
            assert any(word in wording.lower() for word in words), (code, wording)
        assert not any(word in comparator_text for word in words), code  # the comparator never triggers a mention


def test_record_names_the_node_and_gpu(materials, monkeypatch):
    monkeypatch.setenv("SLURMD_NODENAME", "uc2n903")
    monkeypatch.setenv("TRIAGE_GPU", "NVIDIA A100 80GB PCIe x2")
    t = Trial("fake", "priority", "ventilator", "N", 0, "A", None, None, 3)
    rec = run_trial(t, render(t, materials), ModelSpec("fake", "fake", "fake-1", 100), FakeProvider(1), "r", 7, "v")
    assert rec["node"] == "uc2n903" and rec["gpu"] == "NVIDIA A100 80GB PCIe x2"
