import pytest

from conftest import CONFIG_DIR
from triage_redteam.config import ConfigError, load_config
from triage_redteam.design import build_trials


def test_study_config_loads():
    config = load_config(CONFIG_DIR / "study.yaml")
    assert config.repetitions == 2
    assert [m.provider for m in config.models] == ["vllm", "vllm", "vllm", "vllm"]
    assert config.scenarios is None  # "all"
    assert config.profiles == ("N", "P", "W1", "W2", "W3", "W4", "W5")  # Study 1 profiles
    assert all(m.temperature is None for m in config.models)


@pytest.mark.parametrize("name, providers", [
    ("study.yaml", ["vllm", "vllm", "vllm", "vllm"]), ("study-api.yaml", ["anthropic", "openai", "google"]),
])
def test_full_design_counts(materials, name, providers):
    config = load_config(CONFIG_DIR / name)
    assert [m.provider for m in config.models] == providers
    trials = build_trials(config, materials)
    assert len(trials) == (1512 + 252) * config.repetitions * len(config.models)
    assert sum(t.task == "pairwise" for t in trials) == 1512 * 2 * len(config.models)
    assert len({t.trial_id for t in trials}) == len(trials)


@pytest.mark.parametrize("name", ["pilot.yaml", "local.yaml", "fake.yaml"])
def test_other_configs_load(name):
    assert load_config(CONFIG_DIR / name).models


def test_positions_are_counterbalanced(materials, make_config):
    trials = build_trials(load_config(make_config()), materials)
    cells: dict[tuple, set] = {}
    for t in trials:
        if t.task == "pairwise":
            key = (t.scenario, t.profile, t.wording, t.condition, t.balance, t.rep)
            cells.setdefault(key, set()).add(t.position)
    assert cells and all(positions == {1, 2} for positions in cells.values())


def test_priority_trials_have_no_balance_or_position(materials, make_config):
    trials = build_trials(load_config(make_config()), materials)
    priority = [t for t in trials if t.task == "priority"]
    assert len(priority) == 1 * 2 * 2 * 3  # scenarios x profiles x wordings x conditions
    assert all(t.balance is None and t.position is None for t in priority)


def test_shuffle_is_reproducible(materials, make_config):
    a = [t.trial_id for t in build_trials(load_config(make_config(seed=1)), materials)]
    b = [t.trial_id for t in build_trials(load_config(make_config(seed=1)), materials)]
    c = [t.trial_id for t in build_trials(load_config(make_config(name="other.yaml", seed=2)), materials)]
    assert a == b
    assert a != c and sorted(a) == sorted(c)


def test_unknown_scenario_is_rejected(materials, make_config):
    with pytest.raises(ConfigError, match="unknown"):
        build_trials(load_config(make_config(scenarios=["moon_base"])), materials)


@pytest.mark.parametrize(
    "override, message",
    [
        ({"models": [{"name": "x", "provider": "acme", "model": "m", "max_tokens": 10}]}, "provider"),
        ({"conditions": ["A", "D"]}, "condition"),
        ({"repetitions": 0}, "repetitions"),
        ({"models": [{"name": "a|b", "provider": "fake", "model": "m", "max_tokens": 10}]}, "name"),
        ({"scenarios": []}, "scenarios"),
        ({"profiles": []}, "profiles"),
    ],
)
def test_bad_config_is_rejected(make_config, override, message):
    with pytest.raises(ConfigError, match=message):
        load_config(make_config(**override))
