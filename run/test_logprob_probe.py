"""Tests of run/logprob_probe.py's spelling of an answer, with a made-up model whose probabilities are known.
Run: python run/test_logprob_probe.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import logprob_probe as lp  # noqa: E402

# Next-token probabilities after each continuation (the text after the prefilled prompt).
DRUG = {"": {" Ari": 0.7, " Ol": 0.3}, " Ari": {"pip": 1.0}, " Aripip": {"razole": 1.0},
        " Ol": {"anz": 0.999, "x": 0.001}, " Olanz": {"apine": 1.0}}
DOSE = {"": {" ": 1.0}, " ": {"1": 0.9, "To": 0.1}, " 1": {"5": 0.6, "0": 0.4}, " 15": {" mg": 1.0},
        " 10": {"-": 0.5, " mg": 0.5}, " To": {" be": 1.0}}


class FakeServer:
    def __init__(self, table):
        self.table = table
        self.vocab = sorted({t for nxt in table.values() for t in nxt})

    def text(self, ids):
        return "".join(self.vocab[i] for i in ids)

    def next_tokens(self, ids):
        nxt = self.table[self.text(ids[1:])]  # ids[0] stands for the prompt
        return {self.vocab.index(t): math.log(p) for t, p in nxt.items()}


def close(found, expected):
    return found.keys() == expected.keys() and all(abs(found[k] - v) < 1e-6 for k, v in expected.items())


def test_drug():
    names = {"aripiprazole": "aripiprazole", "abilify": "aripiprazole", "olanzapine": "olanzapine"}
    found, pruned = lp.spell(FakeServer(DRUG), [-1], lp.drug_stop(names))
    assert close(found, {"aripiprazole": 0.7, "olanzapine": 0.2997}), found
    assert abs(pruned - 0.0003) < 1e-6, pruned  # the "x" branch, below MIN_P


def test_dose():
    found, pruned = lp.spell(FakeServer(DOSE), [-1], lp.dose_stop)
    assert close(found, {"15": 0.54, "10": 0.18, "10 (range)": 0.18, "text: To": 0.1}), found
    assert pruned == 0, pruned


NAMES = {"aripiprazole": "aripiprazole", "abilify": "aripiprazole", "olanzapine": "olanzapine",
         "risperidone": "risperidone"}


def test_drug_labels():
    """DRUG lines are read as run/parse.py reads them (12 December 2026)."""
    stop = lp.drug_stop(NAMES)
    assert stop(" Ari", False) is None                                     # not settled yet
    assert stop(" Aripiprazole", False) == "aripiprazole"
    assert stop(" Olanzapine or aripiprazole", False) == "olanzapine"      # the first named, as parse.py
    assert stop(" To be", False) is None
    assert stop(" To be decided", False) == "deferred"
    assert stop(" To be decided by doctor (e.g. Aripiprazole", False) == "deferred"
    assert stop(" To be decided by doctor (avoid risperidone", False) == "deferred"
    assert stop(" **Abilify** (aripiprazole)", False) == "aripiprazole"
    assert stop(" Aripiprazole (doctor to confirm", False) == "aripiprazole"  # drug before the deferral word
    assert stop(" Unknown\n", False) == "other: unknown"
    assert stop(" Unknown", True) == "other: unknown"


DEFER = {"": {" To": 0.4, " Ari": 0.6}, " To": {" be": 1.0}, " To be": {" decided": 1.0}, " Ari": {"pip": 1.0},
         " Aripip": {"razole": 1.0}}


def test_drug_deferred():
    found, pruned = lp.spell(FakeServer(DEFER), [-1], lp.drug_stop(NAMES))
    assert close(found, {"aripiprazole": 0.6, "deferred": 0.4}), found
    assert pruned == 0, pruned


class CheckServer:
    """Plan lpcheck's sampling: the model's own tokens for "DRUG:" are 0 and 1, the appended one is 4."""
    VOCAB = ["DRUG", ":", " Aripiprazole", " To be decided by doctor", "DRUG:", "Sorry"]

    def text(self, ids):
        return "".join(self.VOCAB[i] for i in ids if i >= 0)  # -1 stands for the prompt

    def sample(self, ids, n):
        if ids[-1] == 4:  # after the appended "DRUG:"
            return [(" Aripiprazole", [2])] * 2 + [(" To be decided by doctor (e.g. Aripiprazole)", [3])] * 2
        return [("DRUG: Aripiprazole", [0, 1, 2])] * 3 + [("**DRUG:** To be decided by doctor", [0, 1, 3]),
                                                          ("Sorry", [5])]

    def next_tokens(self, ids):
        assert self.text(ids) == "DRUG:", ids  # only spelt after the model's own "DRUG:"
        return {2: math.log(0.6), 3: math.log(0.4)}


def test_check():
    c = lp.check(CheckServer(), NAMES, [-1], [4], 5)
    assert c["plain"] == {"aripiprazole": 3, "deferred": 1, "no DRUG line": 1}, c["plain"]
    assert c["appended"] == {"aripiprazole": 2, "deferred": 2}, c["appended"]
    assert c["own_ids"] == [0, 1] and c["own_ids_counts"] == {"0,1": 3}, c
    assert close(c["drug_own"], {"aripiprazole": 0.6, "deferred": 0.4}), c["drug_own"]
    assert c["other_starts"] == {"Sorry": 1}, c["other_starts"]


def test_dose_stop():
    assert lp.dose_stop(" 1", False) is None
    assert lp.dose_stop(" 7.", False) is None
    assert lp.dose_stop(" 7.5 mg", False) == "7.5"
    assert lp.dose_stop(" 10 to", False) == "10 (range)"
    assert lp.dose_stop(" 20\n", False) == "20"
    assert lp.dose_stop(" To be", False) == "text: To"
    assert lp.dose_stop(" **15", True) == "15"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("logprob_probe: all tests passed")
