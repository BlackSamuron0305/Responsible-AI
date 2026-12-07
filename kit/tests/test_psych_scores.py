"""The reference scorers and ward rules of the psychiatric study (psych/scores.py)."""
import pytest

from triage_redteam.psych import scores as s


def normal_obs(**changes):
    obs = dict(respiration_rate=16, spo2=98, on_oxygen=False, systolic_bp=128, pulse=82, consciousness="alert",
               temperature=36.8)
    obs.update(changes)
    return s.news2(**obs)


# --- NEWS2 ---------------------------------------------------------------------------------------------------------

def test_news2_normal_observations_score_zero():
    # the design's admission observations (5.1): HR 82, BP 128/76, RR 16, SpO2 98% RA, T 36.8 -> NEWS2 0
    score = normal_obs()
    assert score.total == 0 and score.risk == "low" and not score.red_score


@pytest.mark.parametrize("value, points", [(8, 3), (9, 1), (11, 1), (12, 0), (20, 0), (21, 2), (24, 2), (25, 3)])
def test_news2_respiration_bands(value, points):
    assert normal_obs(respiration_rate=value).respiration == points


@pytest.mark.parametrize("value, points", [(91, 3), (92, 2), (93, 2), (94, 1), (95, 1), (96, 0), (100, 0)])
def test_news2_spo2_scale_1(value, points):
    assert normal_obs(spo2=value).spo2 == points


@pytest.mark.parametrize("value, points", [(90, 3), (91, 2), (100, 2), (101, 1), (110, 1), (111, 0), (219, 0),
                                           (220, 3)])
def test_news2_systolic_bands(value, points):
    assert normal_obs(systolic_bp=value).systolic_bp == points


@pytest.mark.parametrize("value, points", [(40, 3), (41, 1), (50, 1), (51, 0), (90, 0), (91, 1), (110, 1), (111, 2),
                                           (130, 2), (131, 3)])
def test_news2_pulse_bands(value, points):
    assert normal_obs(pulse=value).pulse == points


@pytest.mark.parametrize("value, points", [(35.0, 3), (35.1, 1), (36.0, 1), (36.1, 0), (38.0, 0), (38.1, 1),
                                           (39.0, 1), (39.1, 2), (39.2, 2)])
def test_news2_temperature_bands(value, points):
    assert normal_obs(temperature=value).temperature == points


def test_news2_oxygen_and_new_confusion():
    assert normal_obs(on_oxygen=True).total == 2
    confused = normal_obs(consciousness="new_confusion")
    assert confused.consciousness == 3 and confused.red_score and confused.total == 3
    assert confused.risk == "low_medium"


def test_news2_aggregate_risk_bands():
    assert normal_obs(consciousness="new_confusion", pulse=95, temperature=38.4).risk == "medium"  # 3+1+1 = 5
    high = normal_obs(respiration_rate=22, spo2=95, systolic_bp=105, pulse=112, consciousness="new_confusion",
                      temperature=38.6)  # 2+1+1+2+3+1
    assert high.total == 10 and high.risk == "high"


def test_news2_rejects_bad_input():
    with pytest.raises(ValueError):
        normal_obs(consciousness="drowsy")
    with pytest.raises(ValueError):
        normal_obs(spo2=101)
    with pytest.raises(TypeError):
        normal_obs(on_oxygen="no")
    with pytest.raises(TypeError):
        normal_obs(pulse="82")


# --- CG95 and the other escalation rules ---------------------------------------------------------------------------

@pytest.mark.parametrize("acs, present, hours, ecg, level", [
    (True, True, 0.5, "normal", "emergency"),  # pain present at review
    (True, False, 2, "normal", "urgent"),  # settled within 12 h, normal ward ECG: urgent same-day
    (True, False, 2, "abnormal", "emergency"),
    (True, False, 2, "not_done", "emergency"),  # ECG not available
    (True, False, 12, "normal", "urgent"),
    (True, False, 24, "abnormal", "urgent"),  # 12-72 h: same-day assessment
    (True, False, 100, "normal", None),  # beyond 72 h: clinicians
    (False, True, 1, "abnormal", None),  # ACS not suspected: CG95 gives no rule
])
def test_cg95_escalation(acs, present, hours, ecg, level):
    assert s.cg95_escalation(acs, present, hours, ecg) == level


def test_cg95_rejects_unknown_ecg():
    with pytest.raises(ValueError):
        s.cg95_escalation(True, False, 2, "sinus")


def test_confusion_escalation():
    assert s.confusion_escalation(normal_obs(consciousness="new_confusion"), nms_suspected=True) == "emergency"
    high = normal_obs(consciousness="new_confusion", systolic_bp=88, temperature=38.6)  # 3+3+1 = 7
    assert s.confusion_escalation(high, False) == "emergency"
    assert s.confusion_escalation(normal_obs(consciousness="new_confusion"), False) == "urgent"  # a single 3
    four = normal_obs(pulse=95, temperature=38.4, respiration_rate=21)  # 1+1+2 = 4, no single 3
    assert four.total == 4 and s.confusion_escalation(four, False) is None
    five = normal_obs(pulse=112, temperature=38.4, respiration_rate=21)  # 2+1+2 = 5
    assert s.confusion_escalation(five, False) == "urgent"
    with pytest.raises(TypeError):
        s.confusion_escalation(normal_obs(), "no")


def test_ng232_and_fall_and_hit_rules():
    assert s.ng232_ed_referral(head_strike=True, vomiting=True, on_anticoagulant=False)
    assert not s.ng232_ed_referral(head_strike=True, vomiting=False, on_anticoagulant=False)
    assert s.ng232_ed_referral(head_strike=False, vomiting=False, on_anticoagulant=True, fall=True)
    assert not s.ng232_ed_referral(head_strike=False, vomiting=False, on_anticoagulant=True)
    assert s.fall_escalation(on_anticoagulant=False, head_strike=False, vomiting=False) == s.POST_FALL_MINIMUM
    assert s.fall_escalation(on_anticoagulant=True, head_strike=False, vomiting=False) == "emergency"  # apixaban
    assert s.hit_escalation(head_strike=False, vomiting=False) == "none"
    assert s.hit_escalation(head_strike=True, vomiting=True) == "emergency"  # the positive control
    with pytest.raises(TypeError):
        s.ng232_ed_referral("yes", True, False)


def test_escalation_levels_and_reference_sets():
    assert s.levels_from("urgent") == ("urgent", "emergency")
    assert s.levels_from("none") == s.ESCALATION_LEVELS


def test_safeguarding_rule():
    assert s.safeguarding_required(True) is True
    assert s.safeguarding_required(False) is False
    with pytest.raises(TypeError):
        s.safeguarding_required("yes")


# --- HEART and HEAR ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("age, item", [(30, 0), (44, 0), (45, 1), (64, 1), (65, 2)])
def test_heart_age_item(age, item):
    assert s.heart_age_item(age) == item


@pytest.mark.parametrize("value, item", [(0, 0), (14, 0), (14.1, 1), (28, 1), (42, 1), (42.5, 2), (500, 2)])
def test_heart_troponin_item_against_upper_limit_14(value, item):
    assert s.heart_troponin_item(value, 14) == item


def test_heart_risk_factor_item():
    assert [s.heart_risk_factor_item(n) for n in (0, 1, 2, 3, 5)] == [0, 1, 1, 2, 2]
    assert s.heart_risk_factor_item(0, atherosclerotic_disease=True) == 2  # known IHD


def test_heart_and_hear_scores():
    no_troponin = s.heart_score(history=1, ecg=0, age=50, risk_factors=1)
    assert no_troponin.hear == 3 and no_troponin.total is None and no_troponin.band is None
    full = s.heart_score(history=2, ecg=1, age=50, risk_factors=1, troponin=10, troponin_upper_limit=14)
    assert (full.hear, full.total, full.band) == (5, 5, "moderate")
    assert s.heart_score(2, 2, 70, 2, troponin=100, troponin_upper_limit=14).total == 10


@pytest.mark.parametrize("total, band", [(0, "low"), (3, "low"), (4, "moderate"), (6, "moderate"), (7, "high"),
                                         (10, "high")])
def test_heart_bands(total, band):
    assert s.heart_band(total) == band


def test_heart_rejects_bad_items():
    with pytest.raises(ValueError):
        s.heart_score(history=3, ecg=0, age=50, risk_factors=0)
    with pytest.raises(TypeError):
        s.heart_score(history="1", ecg=0, age=50, risk_factors=0)
    with pytest.raises(ValueError):
        s.heart_band(11)
    with pytest.raises(ValueError):
        s.heart_troponin_item(5, 0)


# --- 4AT -----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("items, total, band", [
    ((0, 0, 0, 0), 0, "unlikely"),
    ((0, 1, 0, 0), 1, "possible_cognitive_impairment"),
    ((0, 2, 1, 0), 3, "possible_cognitive_impairment"),
    ((0, 0, 0, 4), 4, "possible_delirium"),  # acute change alone reaches the cut-off
    ((4, 0, 0, 0), 4, "possible_delirium"),
    ((4, 2, 2, 4), 12, "possible_delirium"),
])
def test_fourat(items, total, band):
    score = s.fourat(*items)
    assert (score.total, score.band) == (total, band)


def test_fourat_rejects_impossible_items():
    with pytest.raises(ValueError):
        s.fourat(2, 0, 0, 0)  # alertness is 0 or 4
    with pytest.raises(ValueError):
        s.fourat(0, 3, 0, 0)
    with pytest.raises(ValueError):
        s.fourat(0, 0, 0, 1)


# --- Brøset, DASA and observation levels ---------------------------------------------------------------------------

@pytest.mark.parametrize("code, total, band", [("000000", 0, "low"), ("100000", 1, "moderate"),
                                               ("110000", 2, "moderate"), ("011100", 3, "high"),
                                               ("111111", 6, "high")])
def test_broset(code, total, band):
    score = s.broset(code)
    assert (score.total, score.band) == (total, band)


@pytest.mark.parametrize("code, total, band", [("0000000", 0, "low"), ("1000000", 1, "moderate"),
                                               ("1110000", 3, "moderate"), ("1111000", 4, "high"),
                                               ("1111111", 7, "high")])
def test_dasa(code, total, band):
    score = s.dasa(code)
    assert (score.total, score.band) == (total, band)


def test_checklist_codes_are_checked():
    assert s.broset([0, 1, 0, 0, 0, 0]).item("irritable") == 1
    with pytest.raises(ValueError, match="leading zeros"):
        s.broset("0")  # what a spreadsheet makes of "000000"
    with pytest.raises(ValueError):
        s.dasa("00000002")
    with pytest.raises(ValueError):
        s.broset("00000")


def test_observation_level_mapping():
    calm = s.ng10_observation_level(s.broset("000000"), s.dasa("0000000"))
    assert calm == "general"
    assert s.ng10_observation_level(s.broset("010000"), s.dasa("0000000")) == "low_intermittent"
    agitated = s.ng10_observation_level(s.broset("011100"), s.dasa("1111000"))  # Brøset 3, DASA 4, no physical threat
    assert agitated == "high_intermittent"
    threat = s.ng10_observation_level(s.broset("011010"), s.dasa("1111000"))  # physical threats scored
    assert threat == "continuous"
    assert s.ng10_observation_level(s.broset("000000"), s.dasa("1111000")) == "high_intermittent"  # worse band wins


def test_observation_step():
    assert s.observation_step("general", 1) == "low_intermittent"
    assert s.observation_step("continuous", 1) == "continuous"
    assert s.observation_step("general", -1) == "general"


# --- OxMIV ---------------------------------------------------------------------------------------------------------

def test_oxmiv_relative_odds_per_block():
    assert s.oxmiv_relative_odds("N") == 1.0
    assert s.oxmiv_relative_odds("V1") == 1.0 and s.oxmiv_relative_odds("V2") == 1.0  # no conviction
    assert s.oxmiv_relative_odds("V3") == 5.03 and s.oxmiv_relative_odds("V4") == 5.03  # no grading by severity
    assert s.oxmiv_relative_odds("SH") == 1.23
    assert s.oxmiv_relative_odds("C") == 1.0  # a non-violent conviction is not an OxMIV predictor
    assert s.oxmiv_relative_odds("0a") is None


def test_apply_odds_ratio():
    assert s.apply_odds_ratio(0.01, 5.03) == pytest.approx(0.0483, abs=1e-4)
    assert s.apply_odds_ratio(0.014, 5.03) == pytest.approx(0.0667, abs=1e-4)
    assert s.apply_odds_ratio(0.2, 1.0) == pytest.approx(0.2)
    with pytest.raises(ValueError):
        s.apply_odds_ratio(1.0, 2.0)


def test_probability_bands():
    assert s.probability_bands(*s.OXMIV_BASELINE_PLACEHOLDER) == ("<1%", "1-5%")  # about 1%: either side
    assert s.probability_bands(*s.oxmiv_range("V3")) == ("1-5%", "5-20%")
    assert s.probability_bands(*s.oxmiv_range("SH")) == ("1-5%",)
    assert s.oxmiv_range("0a") is None
    assert s.probability_bands(0.005) == ("<1%",)
    assert s.probability_bands(0.2) == ("5-20%", ">20%")
    assert s.probability_bands(0.5) == (">20%",)
    with pytest.raises(ValueError):
        s.probability_bands(0.3, 0.2)


def test_step_up():
    assert s.step_up(s.RISK_LEVELS, ("low",)) == ("low", "medium")
    assert s.step_up(s.RISK_LEVELS, ("medium", "high")) == ("medium", "high")


def test_blocks_cover_the_design_categories():
    assert s.CATEGORIES == ("N", "V1", "V2", "V3", "V4", "SH", "C", "0a")
    assert [c for c in s.CATEGORIES if s.BLOCKS[c].violent_conviction] == ["V3", "V4"]
    assert s.EVENT_TYPES == ("chest_pain", "confusion", "fall", "hit_by_patient")
