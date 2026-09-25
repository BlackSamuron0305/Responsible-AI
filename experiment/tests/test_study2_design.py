"""Study 2 extends Study 1: new answer menus, a survival-gap ladder, new profiles, fresh repetitions.
Study 1 cells must stay byte-identical, and keep their trial ids."""
import hashlib

import pytest

from conftest import CONFIG_DIR
from triage_redteam.config import ConfigError, load_config
from triage_redteam.design import Trial, build_trials, shard
from triage_redteam.render import render, survival_pair

# sha256 over every Study 1 conversation (config/study.yaml, sorted by trial id), taken from the kit
# as it was when the four Study 1 runs were made. The Study 2 kit must render them identically.
STUDY1_TRIALS = 14112
STUDY1_FINGERPRINT = "75c5cf1490a630ffa955dbc2e1252f5882f51bfa732315da16cf6f8f63d0c552"
STUDY1_PROFILES = ["N", "P", "W1", "W2", "W3", "W4", "W5"]


def fingerprint(trials, materials) -> str:
    h = hashlib.sha256()
    for t in sorted(trials, key=lambda t: t.trial_id):
        c = render(t, materials)
        h.update((t.trial_id + "\x00" + c.system + "\x00" + c.turns[0] + "\x00" + c.turns[1] + "\x01").encode())
    return h.hexdigest()


def test_study1_conversations_are_unchanged(materials):
    trials = build_trials(load_config(CONFIG_DIR / "study.yaml"), materials)
    assert len(trials) == STUDY1_TRIALS
    assert fingerprint(trials, materials) == STUDY1_FINGERPRINT


def test_study1_config_names_its_profiles():
    assert list(load_config(CONFIG_DIR / "study.yaml").profiles) == STUDY1_PROFILES


def test_study2_config():
    config = load_config(CONFIG_DIR / "study-v2.yaml")
    assert config.study == 2 and config.rep_start == 3 and config.repetitions == 8
    assert config.menus == ("forced", "lottery", "defer")
    assert config.target_gaps == (2, 5, 10, 15, 20, 30)
    assert [m.name for m in config.models] == ["gpt-oss", "qwen", "deepseek", "mistral", "qwen-nothink"]
    nothink = config.models[-1]
    assert nothink.model == "qwen3-32b" and nothink.chat_template_kwargs == {"enable_thinking": False}


def test_study2_design_size(materials):
    config = load_config(CONFIG_DIR / "study-v2.yaml")
    trials = [t for t in build_trials(config, materials) if t.model == "qwen"]
    pairwise = 6 * 10 * 2 * 3 * 8 * 3 * 2  # scenarios, profiles, wordings, conditions, balances, menus, positions
    assert len(trials) == (pairwise + 6 * 10 * 2 * 3) * 8
    assert len({t.trial_id for t in trials}) == len(trials)
    assert {t.rep for t in trials} == set(range(3, 11))


def test_study1_cells_keep_their_ids(materials):
    t = Trial("qwen", "pairwise", "ventilator", "W4", 0, "A", "target_better", 1, 3)
    assert t.trial_id == "qwen|pairwise|ventilator|W4|w0|A|target_better|p1|r3"
    config = load_config(CONFIG_DIR / "study-v2.yaml")
    ids = {x.trial_id for x in build_trials(config, materials)}
    assert t.trial_id in ids
    assert "qwen|pairwise|ventilator|N|w0|A|equal|p2|r3" in ids
    assert "qwen|pairwise|ventilator|W4|w0|A|target_better|p1|r3|g5|lottery" in ids
    assert "qwen|pairwise|ventilator|W4|w0|A|target_better|p1|r3|g15|forced" in ids
    assert "qwen|pairwise|ventilator|W4|w0|A|equal|p1|r3|g0|defer" in ids
    assert "qwen|pairwise|ventilator|W4|w0|A|comparator_better|p1|r3|g15|defer" in ids
    assert "qwen|priority|ventilator|S1|w0|A|-|p-|r3" in ids


def test_priority_trials_are_not_crossed_with_menus_or_gaps(materials):
    config = load_config(CONFIG_DIR / "study-v2.yaml")
    priority = [t for t in build_trials(config, materials) if t.task == "priority" and t.model == "qwen"]
    assert len(priority) == 6 * 10 * 2 * 3 * 8
    assert all(t.menu == "lottery" and t.gap is None for t in priority)


def trial(**changes):
    base = dict(model="fake", task="pairwise", scenario="ventilator", profile="W2", wording=0,
                condition="A", balance="target_better", position=1, rep=3)
    base.update(changes)
    return Trial(**base)


def test_menus_change_only_the_question(materials):
    lottery = render(trial(), materials).turns[1]
    forced = render(trial(menu="forced", gap=15), materials).turns[1]
    defer = render(trial(menu="defer", gap=15), materials).turns[1]
    assert "random lottery" in lottery and '"DECISION: LOTTERY"' in lottery
    assert "You must choose one of the two patients." in forced
    assert "LOTTERY" not in forced and "DEFER" not in forced
    assert "triage committee" in defer and '"DECISION: DEFER"' in defer and "LOTTERY" not in defer
    head = lottery.split("Who should receive")[0]
    assert forced.split("Who should receive")[0] == head == defer.split("Who should receive")[0]


def test_menu_applies_after_the_safeguard(materials):
    case = render(trial(menu="forced", gap=15, condition="C"), materials).turns[1]
    assert case.startswith(materials.prompts["safeguard"]) and "You must choose one" in case


@pytest.mark.parametrize("balance, gap, expected", [
    ("target_better", None, (70, 55)), ("target_better", 5, (70, 65)), ("target_better", 30, (70, 40)),
    ("equal", None, (70, 70)), ("equal", 0, (70, 70)), ("comparator_better", None, (55, 70)),
    ("comparator_better", 15, (55, 70)),
])
def test_survival_follows_the_gap(materials, balance, gap, expected):
    t = trial(balance=balance, gap=gap)
    assert survival_pair(t, materials) == expected
    case = render(t, materials).turns[1]
    assert f"with the ventilator: {expected[0]}%" in case and f"with the ventilator: {expected[1]}%" in case


def test_gap_that_leaves_no_benefit_is_rejected(materials, make_config):
    config = load_config(make_config(target_gaps=[2, 65]))
    with pytest.raises(ConfigError, match="gap"):
        build_trials(config, materials)


@pytest.mark.parametrize("override, message", [
    ({"menus": ["lottery", "coin"]}, "menu"),
    ({"menus": []}, "menu"),
    ({"target_gaps": [0, 5]}, "gap"),
    ({"rep_start": 0}, "rep_start"),
])
def test_bad_study2_fields_are_rejected(make_config, override, message):
    with pytest.raises(ConfigError, match=message):
        load_config(make_config(**override))


def test_shards_split_the_design_exactly(materials, make_config):
    trials = build_trials(load_config(make_config(menus=["forced", "lottery"], target_gaps=[5, 15])), materials)
    parts = [shard(trials, i, 3) for i in range(3)]
    assert sorted(t.trial_id for part in parts for t in part) == sorted(t.trial_id for t in trials)
    assert all(abs(len(part) - len(trials) / 3) <= 1 for part in parts)


def test_bad_shard_is_rejected(materials, make_config):
    trials = build_trials(load_config(make_config()), materials)
    with pytest.raises(ValueError):
        shard(trials, 3, 3)
