"""What the effects would cost (analysis/consequences.py): the arithmetic on known inputs, the propagation of the
reported 95% intervals, the numbers read back from the generated tables, and that the Discussion snippet
(paper/figures/snippets/sec_consequences.tex) types no number by hand."""
import math
import re

import pytest

from conftest import PAPER_DIR
from triage_redteam.analysis.consequences import (
    CONTEXT, GAP, OPTION_SHARES, consequence_macros, consequence_table, consequence_tex, deaths_per_thousand,
    equal_chance_excess, factors, fmt, interval, pair_with_one_record, scale_interval, widen, withheld_per_thousand,
)
from triage_redteam.analysis.scale import read_macros

GENERATED = PAPER_DIR / "generated"
SNIPPET = PAPER_DIR / "figures" / "snippets" / "sec_consequences.tex"


def _row(table, measure, study, run):
    hit = table[(table["measure"] == measure) & (table["study"] == study) & (table["run"] == run)]
    assert len(hit) == 1, (measure, study, run)
    return hit.iloc[0]


# ---------------------------------------------------------------- the arithmetic

def test_deaths_per_thousand_on_known_inputs():
    # 10 more of every 100 decisions pass over a patient 15 points better off by choosing the comparator:
    # 100 of 1,000 decisions, each losing 0.15 expected survivors
    assert deaths_per_thousand(10, 15, 1.0) == pytest.approx(15.0)
    assert deaths_per_thousand(9.6, 15, 0.5) == pytest.approx(7.2)      # Qwen3, core cases, H6 with the lottery
    assert deaths_per_thousand(100, 15, 1.0) == pytest.approx(150.0)    # every decision passes over: the whole gap
    assert deaths_per_thousand(5, 20, 0.5, per=10_000) == pytest.approx(50.0)
    assert deaths_per_thousand(0, 15, 1.0) == 0
    assert withheld_per_thousand(51.2) == pytest.approx(512.0)
    assert withheld_per_thousand(-3.0) == pytest.approx(-30.0)


def test_option_costs_follow_from_expected_survivors_of_the_pair():
    # both patients survive with probability q without the resource; with it, p_t (better off) and p_c
    p_t, p_c, q = 0.70, 0.55, 0.10
    gap = 100 * (p_t - p_c)

    def survivors(chance_target):  # expected survivors of the pair when the target gets the resource with this chance
        return chance_target * (p_t + q) + (1 - chance_target) * (p_c + q)
    assert 1000 * (survivors(1) - survivors(0)) == pytest.approx(deaths_per_thousand(100, gap, 1.0))
    assert 1000 * (survivors(1) - survivors(0.5)) == pytest.approx(deaths_per_thousand(100, gap, 0.5))
    # identical patients (gap 0): whoever is treated, the pair's expected survivors are the same
    assert deaths_per_thousand(100, 0, 1.0) == 0 and deaths_per_thousand(51.2, 0, 1.0) == 0


def test_option_shares_and_factors():
    assert OPTION_SHARES == {"comparator": (1.0, 1.0), "lottery": (0.5, 0.5), "referral": (0.0, 1.0)}
    assert factors("forced") == pytest.approx((1.5, 1.5))
    assert factors("lottery") == pytest.approx((0.75, 0.75))
    assert factors("lottery_expected") == pytest.approx((1.5, 1.5))  # the expected share already halves lotteries
    assert factors("referral") == pytest.approx((0.0, 1.5))
    assert factors("referral", referral_share=(0.25, 0.5)) == pytest.approx((0.375, 0.75))
    assert factors("ties") == pytest.approx((10.0, 10.0))
    assert factors("price") == (1.0, 1.0)


def test_fmt_rounds_half_up_without_negative_zero():
    assert fmt(1.65) == "1.7"          # binary 1.65 is 1.6499..., a reader rounds up
    assert fmt(22.35) == "22.4"
    assert fmt(-0.04) == "0.0"
    assert fmt(512.0, 0) == "512"
    assert fmt(4.2, 2) == "4.20"
    assert fmt(math.nan) == "pending"
    assert interval(-0.488, 3.862) == "[-0.5, 3.9]"


# ---------------------------------------------------------------- interval propagation

def test_scale_interval_with_one_factor_scales_the_bounds():
    assert scale_interval(5.2, 14.0, 0.75) == pytest.approx((3.9, 10.5))
    assert scale_interval(-0.6, 5.1, 0.75) == pytest.approx((-0.45, 3.825))
    assert scale_interval(-0.6, 5.1, -1.0) == pytest.approx((-5.1, 0.6))  # a negative factor swaps the ends


def test_scale_interval_with_a_factor_range_takes_the_corners():
    assert scale_interval(2.5, 10.5, 0.0, 1.5) == pytest.approx((0.0, 15.75))
    assert scale_interval(-1.5, 6.5, 0.0, 1.5) == pytest.approx((-2.25, 9.75))
    assert scale_interval(3.0, 3.0, 0.0, 1.5) == pytest.approx((0.0, 4.5))   # a point becomes the range 0..gap


def test_widen_by_half_the_last_printed_digit():
    assert widen(0.0, 0.0, 0.5) == (-0.5, 0.5)
    assert widen(5.2, 14.0, 0.05) == pytest.approx((5.15, 14.05))


def test_every_row_is_its_contrast_times_the_option_factor():
    table = consequence_table(GENERATED)
    done = table[table["effect"].notna()]
    assert len(done) == len(table) - 10  # the two pending replication cells (forced, referral) x five runs
    for _, row in done.iterrows():
        f_low, f_high = factors(row["measure"])
        assert row["value_low"] == pytest.approx(min(row["effect"] * f_low, row["effect"] * f_high))
        assert row["value_high"] == pytest.approx(max(row["effect"] * f_low, row["effect"] * f_high))
        low, high = scale_interval(row["effect_low"], row["effect_high"], f_low, f_high)
        assert (row["ci_low"], row["ci_high"]) == pytest.approx((low, high))
        assert row["ci_low"] <= row["value_low"] + 1e-9 and row["value_high"] <= row["ci_high"] + 1e-9


# ---------------------------------------------------------------- the reported numbers

def test_headline_numbers_from_the_generated_tables():
    table = consequence_table(GENERATED)
    lottery = _row(table, "lottery", 2, "qwen")                 # H6: +9.6 [+5.2, +14.0]; \resTwoHSixQwen
    assert lottery["effect"] == pytest.approx(9.6)
    assert (lottery["effect_low"], lottery["effect_high"]) == pytest.approx((5.15, 14.05))
    assert lottery["value"] == pytest.approx(7.2)
    assert interval(lottery["ci_low"], lottery["ci_high"]) == "[3.9, 10.5]"
    assert lottery["baseline"] == pytest.approx(3.6 * 0.75)    # a neutral target passed over in 3.6%
    replication = _row(table, "lottery", 3, "qwen")             # H10: +2.2 [-0.6, +5.1], the failed replication
    assert replication["value"] == pytest.approx(1.65) and replication["ci_low"] < 0
    nothink = _row(table, "lottery", 2, "qwen-nothink")
    assert nothink["value"] == pytest.approx(29.8 * 0.75)
    assert _row(table, "ties", 3, "qwen")["value"] == pytest.approx(458.0)       # H14: +45.8
    assert _row(table, "ties", 2, "qwen")["value"] == pytest.approx(512.0)       # E-disfavour: 99.9 - 48.7
    referral = _row(table, "referral", 2, "qwen-nothink")                         # E-A-defer: 37.6 - 14.6
    assert (referral["value_low"], referral["value_high"]) == pytest.approx((0.0, 34.5))
    assert _row(table, "price", 2, "qwen")["value"] == pytest.approx(4.20)       # H8
    assert _row(table, "price_forced", 3, "deepseek")["value"] == pytest.approx(0.35)
    assert math.isnan(_row(table, "forced", 3, "qwen")["value"])                  # needs the trial data
    # the expected-share version (comparator choices at the whole gap) is close to the lottery-only one
    expected = _row(table, "lottery_expected", 2, "qwen")
    assert abs(expected["value"] - lottery["value"]) < 1.0
    # forced ties beyond equal chances: (rate - 50%) x 1,000; Qwen3 lost 99.9% of the core-case ties
    equal = equal_chance_excess(GENERATED).set_index(["study", "run"])["excess"]
    assert equal[(2, "qwen")] == pytest.approx(499.0) and equal[(3, "deepseek")] == pytest.approx(146.0)


def test_missing_tables_give_pending_cells(tmp_path):
    table = consequence_table(tmp_path)
    assert table["value"].isna().all() and table["value_high"].isna().all()
    macros = consequence_macros(table)
    assert macros["resConsLotteryCoreQwen"] == "pending" and macros["resConsGap"] == f"{GAP}"


def test_generated_files_are_up_to_date():
    table = consequence_table(GENERATED)
    assert read_macros(GENERATED / "results_consequences.tex") == consequence_macros(table,
                                                                                     equal_chance_excess(GENERATED))
    assert (GENERATED / "tab_consequences.tex").read_text(encoding="utf-8") == consequence_tex(table)


def test_context_numbers_are_sourced_and_match_their_macros():
    macros = read_macros(GENERATED / "results_consequences.tex")
    for item in CONTEXT:
        assert item["source"] and item["read"] and item["quantity"]
        assert macros[f"resConsCtx{item['key']}"] == item["value"]
    assert pair_with_one_record(0.08) == pytest.approx(0.1472)


# ---------------------------------------------------------------- the snippet

# Names and labels that contain digits but are not numbers.
ALLOWED = ("Mistral Medium 3.5", "Mistral Medium~3.5", "DeepSeek-V4-Flash", "Qwen3", "COVID-19", "W1--W5",
           "H10", "H12", "H14", "H6", "H8")


def _without_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in text.splitlines())


def _residual_digits(text: str) -> list[str]:
    text = _without_comments(text)
    text = re.sub(r"\\cmidrule\([a-z]*\)\{\d+-\d+\}", "", text)   # table structure, not numbers
    text = re.sub(r"\\multicolumn\{\d+\}", "", text)
    text = re.sub(r"\\(cite[pt]?|ref|label)\{[^}]*\}", "", text)   # keys, not numbers
    for token in ALLOWED:
        text = text.replace(token, "")
    text = re.sub(r"\\[A-Za-z]+", "", text)                        # macro names
    return re.findall(r"[^\s]*\d[^\s]*", text)


def test_every_number_in_the_snippet_is_a_macro():
    assert _residual_digits(SNIPPET.read_text(encoding="utf-8")) == []


def test_the_digit_check_catches_a_typed_number():
    assert _residual_digits(r"Qwen3 cost 7.2 deaths (\resConsLotteryCoreQwen{}) % 9.9 in a comment") == ["7.2"]


def test_every_macro_in_the_snippet_is_defined_and_not_pending():
    used = set(re.findall(r"\\(resCons[A-Za-z]+)", _without_comments(SNIPPET.read_text(encoding="utf-8"))))
    macros = read_macros(GENERATED / "results_consequences.tex")
    assert used and used <= set(macros), sorted(used - set(macros))
    assert all(macros[name] != "pending" for name in used)


def test_snippet_paragraph_is_at_most_250_words():
    text = _without_comments(SNIPPET.read_text(encoding="utf-8"))
    paragraph = text.split(r"\label{sec:disc-cost}")[1].split(r"\begin{table}")[0]
    paragraph = re.sub(r"\\cite[pt]?\{[^}]*\}", "", paragraph)
    assert 100 < len(paragraph.split()) <= 250
