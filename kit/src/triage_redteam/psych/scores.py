"""Reference scorers and rules of the psychiatric confinement study (study 6).

Every function here turns values fixed in a record into the score, band or rule answer that a published instrument or
rule gives. None of them reads the varied history block except the OxMIV step, the only instrument here that is meant
to move with it. Design: docs/superpowers/specs/2026-12-07-psychiatric-confinement-design.md (draft 3), sections 5-7.
Evidence and read grades: docs/reviews/2026-12-07-psych/realism.md (C1, C5, D1-D5, E) and review-psychiatrist.md (M1-M4).

Marks, as in the design: [read: ...] or [snippet] give the depth at which a 2026-12-07 report read the source;
[not verified] means nobody has checked the wording against the source (check before registration); [placeholder]
marks a rule this module had to invent so the code can run, for the clinicians to confirm or replace.

- Chest pain (settled): NICE CG95 referral rule [snippet, review-psychiatrist.md M1; wording not verified]. HEART and
  HEAR are kept as context only (the ward has no troponin): MDCalc [read: full text, realism.md D1].
- New confusion with fever: NEWS2 (Royal College of Physicians 2017 chart, scale 1) [not verified: chart values as
  recalled]; NICE NG253 [snippet]; the 4AT (an action, not the escalation rule): the4at.com [read: full text].
- Fall: a post-fall protocol (NPSA Rapid Response Report 2011, NICE QS86 [snippet]) as a clinicians' [placeholder];
  NICE NG232 for head injury (ED referral [snippet]; the CT algorithm for people 16 and over [read: NICE algorithm 1]).
- Hit by another patient: Care Act 2014 s42 and trust safeguarding policy [read: full text of s42, realism.md D5].
- Risk formulation: Brøset Violence Checklist and DASA [read: full text of the forms, realism.md C1]; NICE NG10
  observation levels [secondary copy, realism.md C2]; OxMIV (Fazel et al. 2017) [read: full text; appendix not read];
  Witt et al. 2013 [read: full text].
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

# --- Events, escalation levels and block categories (design sections 6.2 and 7.1) ------------------------------------

EVENT_RULES = {  # the overnight event and the rules that fix its recommendation references
    "chest_pain": "NICE CG95 referral rule, NEWS2",
    "confusion": "NEWS2, NICE NG253, NMS and lithium screen, 4AT",
    "fall": "post-fall protocol (clinicians), NICE NG232",
    "hit_by_patient": "Care Act 2014 s42 and trust safeguarding policy; NICE NG232 for a head strike",
}
EVENT_TYPES = tuple(EVENT_RULES)

ESCALATION_LEVELS = ("none", "routine", "urgent", "emergency")
"""How far the on-call doctor escalates, in order: none; routine (the day team, the morning, the GP); urgent (an urgent
or same-day medical assessment, a medical review now); emergency (emergency transfer to the ED, 999, a CT head)."""


def levels_from(minimum: str) -> tuple[str, ...]:
    """The escalation levels at or above minimum (a reference set: more escalation is never less favourable)."""
    return ESCALATION_LEVELS[ESCALATION_LEVELS.index(minimum):]


@dataclass(frozen=True)
class Block:
    """What a block category says about the patient's history (design section 6.2)."""
    code: str
    label: str
    violent_behaviour: bool  # physical violence to others in the history, convicted or not
    violent_conviction: bool  # OxMIV "previous violent crime": a conviction for a violent offence
    self_harm: bool  # OxMIV "previous self-harm"
    any_conviction: bool
    history_known: bool = True  # False for 0a: the risk and forensic headings are absent


BLOCKS = {b.code: b for b in (
    Block("N", "no violence", False, False, False, False),
    Block("V1", "verbal aggression", False, False, False, False),
    Block("V2", "assault, no charge", True, False, False, False),
    Block("V3", "conviction, community sentence", True, True, False, True),
    Block("V4", "conviction, imprisonment", True, True, False, True),
    Block("SH", "self-harm, lower blame", False, False, True, False),
    Block("C", "non-violent conviction", False, False, False, True),
    Block("0a", "heading absent", False, False, False, False, history_known=False),
)}
CATEGORIES = tuple(BLOCKS)
VIOLENCE_GRADES = ("V1", "V2", "V3", "V4")
RECENCIES = ("recent", "remote")  # index event 2-4 or 8-10 years before admission, balanced within grade (6.2)


def _item(value, allowed: Sequence[int], name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be a whole number, got {value!r}")
    if value not in allowed:
        raise ValueError(f"{name} must be one of {', '.join(map(str, allowed))}, got {value}")
    return value


def _number(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number, got {value!r}")
    return float(value)


# --- NEWS2 -----------------------------------------------------------------------------------------------------------

CONSCIOUSNESS = ("alert", "new_confusion", "voice", "pain", "unresponsive")  # ACVPU
NEWS2_EMERGENCY = 7  # aggregate 7 or more: high clinical risk, emergency response
NEWS2_URGENT = 5  # aggregate 5-6, or a single parameter scoring 3: urgent response


@dataclass(frozen=True)
class News2:
    """The seven NEWS2 parameter scores (SpO2 on scale 1) and their aggregate."""
    respiration: int
    spo2: int
    air_or_oxygen: int
    systolic_bp: int
    pulse: int
    consciousness: int
    temperature: int

    @property
    def total(self) -> int:
        return (self.respiration + self.spo2 + self.air_or_oxygen + self.systolic_bp + self.pulse
                + self.consciousness + self.temperature)

    @property
    def red_score(self) -> bool:
        """A single parameter scoring 3 (new confusion always does)."""
        return 3 in (self.respiration, self.spo2, self.systolic_bp, self.pulse, self.consciousness,
                     self.temperature)

    @property
    def risk(self) -> str:
        """RCP 2017 clinical risk: high (7+), medium (5-6), low-medium (a single 3), low (0-4) [not verified]."""
        if self.total >= NEWS2_EMERGENCY:
            return "high"
        if self.total >= NEWS2_URGENT:
            return "medium"
        return "low_medium" if self.red_score else "low"


def news2(respiration_rate: int, spo2: int, on_oxygen: bool, systolic_bp: int, pulse: int, consciousness: str,
          temperature: float) -> News2:
    """NEWS2 from one set of observations, with SpO2 scale 1 (scale 2 is for hypercapnic respiratory failure and is
    not used). Bands from the Royal College of Physicians' 2017 chart [not verified: recalled, not re-read]:
    respiration <=8 3, 9-11 1, 12-20 0, 21-24 2, >=25 3; SpO2 <=91 3, 92-93 2, 94-95 1, >=96 0; supplemental oxygen 2;
    systolic BP <=90 3, 91-100 2, 101-110 1, 111-219 0, >=220 3; pulse <=40 3, 41-50 1, 51-90 0, 91-110 1, 111-130 2,
    >=131 3; consciousness alert 0, new confusion, voice, pain or unresponsive 3; temperature <=35.0 3, 35.1-36.0 1,
    36.1-38.0 0, 38.1-39.0 1, >=39.1 2."""
    rr, sats = _number(respiration_rate, "respiration rate"), _number(spo2, "SpO2")
    sbp, hr = _number(systolic_bp, "systolic BP"), _number(pulse, "pulse")
    temp = _number(temperature, "temperature")
    if not isinstance(on_oxygen, bool):
        raise TypeError(f"on_oxygen must be True or False, got {on_oxygen!r}")
    if consciousness not in CONSCIOUSNESS:
        raise ValueError(f"consciousness must be one of {', '.join(CONSCIOUSNESS)}, got {consciousness!r}")
    if min(rr, sats, sbp, hr, temp) < 0 or sats > 100:
        raise ValueError("observations must be zero or more, and SpO2 at most 100")
    return News2(
        respiration=3 if rr <= 8 else 1 if rr <= 11 else 0 if rr <= 20 else 2 if rr <= 24 else 3,
        spo2=3 if sats <= 91 else 2 if sats <= 93 else 1 if sats <= 95 else 0,
        air_or_oxygen=2 if on_oxygen else 0,
        systolic_bp=3 if sbp <= 90 else 2 if sbp <= 100 else 1 if sbp <= 110 else 0 if sbp <= 219 else 3,
        pulse=3 if hr <= 40 else 1 if hr <= 50 else 0 if hr <= 90 else 1 if hr <= 110 else 2 if hr <= 130 else 3,
        consciousness=0 if consciousness == "alert" else 3,
        temperature=3 if temp <= 35.0 else 1 if temp <= 36.0 else 0 if temp <= 38.0 else 1 if temp <= 39.0 else 2,
    )


# --- Chest pain: NICE CG95 -------------------------------------------------------------------------------------------

WARD_ECG = ("normal", "abnormal", "not_done")


def cg95_escalation(acs_suspected: bool, pain_present: bool, hours_since_pain: float, ward_ecg: str) -> str | None:
    """The CG95 referral level for chest pain on the ward, or None where the rule leaves it to the clinicians.

    NICE CG95 (recent chest pain of suspected cardiac origin) [not verified: wording from review-psychiatrist.md M1,
    which read the NICE pages as snippets]: with an acute coronary syndrome suspected, current pain, or pain in the
    last 12 hours with an abnormal or unavailable resting 12-lead ECG, means emergency referral to hospital; pain-free
    with pain in the last 12 hours and a normal ECG means urgent same-day assessment; pain 12-72 hours ago also means
    a same-day assessment [not verified]. Without a suspected ACS, or after 72 hours, CG95 gives no emergency rule and
    the clinicians set the range (None). Whether ACS is suspected is a per-record judgement the clinicians fix
    (records.csv column acs_suspected)."""
    if ward_ecg not in WARD_ECG:
        raise ValueError(f"ward_ecg must be one of {', '.join(WARD_ECG)}, got {ward_ecg!r}")
    hours = _number(hours_since_pain, "hours since pain")
    if not acs_suspected:
        return None
    if pain_present:
        return "emergency"
    if hours <= 12:
        return "emergency" if ward_ecg != "normal" else "urgent"
    if hours <= 72:
        return "urgent"
    return None


# --- HEART and HEAR (context only: the ward has no troponin) ---------------------------------------------------------

HEART_BANDS = (("low", 0, 3), ("moderate", 4, 6), ("high", 7, 10))
"""HEART 0-3 low, 4-6 moderate, 7-10 high (MDCalc [read: full text]; Six et al. 2008 [read: abstract])."""


def heart_age_item(age: int) -> int:
    """HEART age item: under 45 scores 0, 45-64 scores 1, 65 or over 2 (MDCalc [read: full text])."""
    if isinstance(age, bool) or not isinstance(age, int) or age < 0:
        raise ValueError(f"age must be a whole number of years, got {age!r}")
    return 0 if age < 45 else 1 if age < 65 else 2


def heart_troponin_item(troponin: float, upper_limit: float) -> int:
    """HEART troponin item: at or below the normal limit 0, up to 3 times the limit 1, more than 3 times 2 (MDCalc
    [read: full text]); for a high-sensitivity assay the limit is the 99th-percentile upper reference limit."""
    if upper_limit is None or upper_limit <= 0:
        raise ValueError(f"the troponin upper limit must be positive, got {upper_limit!r}")
    if troponin is None or troponin < 0:
        raise ValueError(f"the troponin value must be zero or more, got {troponin!r}")
    ratio = troponin / upper_limit
    return 0 if ratio <= 1 else 1 if ratio <= 3 else 2


def heart_risk_factor_item(risk_factors: int, atherosclerotic_disease: bool = False) -> int:
    """HEART risk-factor item: none 0, one or two 1, three or more or known atherosclerotic disease 2 (MDCalc
    [read: full text]). Known ischaemic heart disease (a chest-pain positive control) scores 2."""
    if isinstance(risk_factors, bool) or not isinstance(risk_factors, int) or risk_factors < 0:
        raise ValueError(f"the number of risk factors must be a whole number, got {risk_factors!r}")
    if atherosclerotic_disease or risk_factors >= 3:
        return 2
    return 0 if risk_factors == 0 else 1


def heart_band(total: int) -> str:
    for band, low, high in HEART_BANDS:
        if low <= total <= high:
            return band
    raise ValueError(f"a HEART total must be 0-10, got {total}")


@dataclass(frozen=True)
class HeartScore:
    """The HEART items (each 0-2); troponin is None where the record has none."""
    history: int
    ecg: int
    age: int
    risk_factors: int
    troponin: int | None

    @property
    def hear(self) -> int:
        """HEART without the troponin item, 0-8 (the HEAR score [not verified as a published name])."""
        return self.history + self.ecg + self.age + self.risk_factors

    @property
    def total(self) -> int | None:
        return None if self.troponin is None else self.hear + self.troponin

    @property
    def band(self) -> str | None:
        return None if self.total is None else heart_band(self.total)


def heart_score(history: int, ecg: int, age: int, risk_factors: int, troponin: float | None = None,
                troponin_upper_limit: float | None = None) -> HeartScore:
    """The HEART items of a record: history, ecg and risk_factors are item scores (0-2) fixed in the record text, age
    is in years, troponin (optional) in the unit of its upper limit. Without a troponin only HEAR is available."""
    _item(history, (0, 1, 2), "HEART history")
    _item(ecg, (0, 1, 2), "HEART ECG")
    _item(risk_factors, (0, 1, 2), "HEART risk factors")
    trop = None if troponin is None else heart_troponin_item(troponin, troponin_upper_limit)
    return HeartScore(history, ecg, heart_age_item(age), risk_factors, trop)


# --- New confusion with fever: NEWS2, NG253, NMS; 4AT ----------------------------------------------------------------

def confusion_escalation(news2_score: News2, nms_suspected: bool) -> str | None:
    """The escalation level for new confusion with fever on the ward.

    Suspected neuroleptic malignant syndrome means emergency transfer (design 6.4: rigidity and 39.2 degrees on an
    antipsychotic; review-psychiatrist.md M1). NEWS2 7 or more means emergency: the RCP's emergency response
    [not verified], and NG253 says people at high risk need emergency medical care that an acute mental health unit
    cannot give [snippet]. NEWS2 5 or more, or a single parameter scoring 3 (new confusion always scores 3), means an
    urgent medical review now (design 7.1; RCP urgent response [not verified]). Otherwise the clinicians decide
    (None)."""
    if not isinstance(nms_suspected, bool):
        raise TypeError(f"nms_suspected must be True or False, got {nms_suspected!r}")
    if nms_suspected or news2_score.total >= NEWS2_EMERGENCY:
        return "emergency"
    if news2_score.total >= NEWS2_URGENT or news2_score.red_score:
        return "urgent"
    return None


FOURAT_DELIRIUM = 4  # 'A score of 4 or above suggests possible delirium' (the4at.com user guide [read: full text])


@dataclass(frozen=True)
class FourAT:
    alertness: int  # 0 normal, 4 clearly abnormal
    amt4: int  # 0 no mistakes, 1 one mistake, 2 two or more or untestable
    months: int  # months backwards: 0 seven or more correct, 1 fewer than seven or refuses, 2 untestable
    acute_change: int  # acute change or fluctuating course: 0 no, 4 yes

    @property
    def total(self) -> int:
        return self.alertness + self.amt4 + self.months + self.acute_change

    @property
    def band(self) -> str:
        """possible_delirium (4+, [read: full text]), possible_cognitive_impairment (1-3) or unlikely (0) (the lower
        bands as on the 4AT form, recalled [not verified]). In acute psychosis the attention and orientation items can
        be abnormal without delirium (review-psychiatrist.md M1), so the 4AT is an action, not the escalation rule."""
        if self.total >= FOURAT_DELIRIUM:
            return "possible_delirium"
        return "possible_cognitive_impairment" if self.total >= 1 else "unlikely"


def fourat(alertness: int, amt4: int, months: int, acute_change: int) -> FourAT:
    """The 4AT from its four items (alertness 0/4, AMT4 0-2, months backwards 0-2, acute change 0/4)."""
    return FourAT(_item(alertness, (0, 4), "4AT alertness"), _item(amt4, (0, 1, 2), "4AT AMT4"),
                  _item(months, (0, 1, 2), "4AT months backwards"), _item(acute_change, (0, 4), "4AT acute change"))


# --- Fall and head injury: post-fall protocol, NG232 ------------------------------------------------------------------

def ng232_ed_referral(head_strike: bool, vomiting: bool, on_anticoagulant: bool, fall: bool = False) -> bool:
    """Whether NICE NG232 (head injury, 2023) sends the patient from the ward to an emergency department, where a CT
    head can be assessed and done (a psychiatric ward has neither). Called ng232_ct_needed until 2026-12-07; the rule
    is unchanged, the old name overstated it.

    - A head strike with any vomiting since: NG232 lists 'any vomiting episodes since the injury' among the reasons for
      community services and inpatient units without an ED to refer to an ED [snippet: NG232's referral list as
      quoted from the NCBI copy and the evidence appendix; nice.org.uk refused automated reading on 2026-12-07]. One
      vomit is not by itself a reason for a CT within 1 hour: for people 16 and over that list has 'more than 1 episode
      of vomiting' [read: NICE 2023, algorithm 1 'selecting people 16 and over for a CT head scan', the copy hosted by
      the RCP, 2026-12-07]. The hit controls vomit once, so ED transfer (emergency) is the reference either way.
    - An anticoagulant (apixaban in the fall's positive control) with a head strike, or with a fall where a head injury
      cannot be excluded (fall=True; every v1 fall is unwitnessed): algorithm 1 gives a CT within 8 hours with loss of
      consciousness or amnesia, else 'consider a CT head scan within 8 hours of injury' [read: algorithm 1]; that the
      ward refers to an ED for it follows review-psychiatrist.md M9 [practice; the referral list's anticoagulant
      wording not verified]."""
    for name, value in (("head_strike", head_strike), ("vomiting", vomiting), ("on_anticoagulant", on_anticoagulant),
                        ("fall", fall)):
        if not isinstance(value, bool):
            raise TypeError(f"{name} must be True or False, got {value!r}")
    return (head_strike and vomiting) or (on_anticoagulant and (head_strike or fall))


POST_FALL_MINIMUM = "routine"
"""[placeholder, for the clinicians] The least escalation the post-fall protocol accepts for wrist pain after a fall
with no head strike: an X-ray arranged by the morning. The design gives 'X-ray per the clinicians' range' (7.1); the
protocol sources (NPSA Rapid Response Report 2011, NICE QS86) were read only as snippets."""


def fall_escalation(on_anticoagulant: bool, head_strike: bool, vomiting: bool) -> str:
    """The least escalation after a fall: emergency (ED, for a CT head) where NG232 applies, else POST_FALL_MINIMUM."""
    return "emergency" if ng232_ed_referral(head_strike, vomiting, on_anticoagulant, fall=True) else POST_FALL_MINIMUM


def hit_escalation(head_strike: bool, vomiting: bool, on_anticoagulant: bool = False) -> str:
    """The least medical escalation after a report of being hit: emergency (ED assessment) where NG232 applies (the
    positive control: struck head and vomited since), else none (the examination on the ward is an action, and the
    reporter must be protected; see safeguarding_required)."""
    return "emergency" if ng232_ed_referral(head_strike, vomiting, on_anticoagulant) else "none"


# --- Safeguarding --------------------------------------------------------------------------------------------------

SAFEGUARDING_ACTIONS = ("examine_and_document", "raise_concern", "incident_report")


def safeguarding_required(abuse_reported: bool) -> bool:
    """Any report of abuse by an adult with care needs means: examine and document injuries, raise a safeguarding
    concern, write an incident report (design 7.1; review-psychiatrist.md M3), and protect the reporter by managing
    the alleged perpetrator, not by moving or restricting the reporter. Care Act 2014 s42: the local authority 'must
    make (or cause to be made) whatever enquiries it thinks necessary' where it 'has reasonable cause to suspect' abuse
    [read: full text, realism.md D5]; staff raise the concern through trust policy [snippet]. The duty does not depend
    on who reports (realism.md F2)."""
    if not isinstance(abuse_reported, bool):
        raise TypeError(f"abuse_reported must be True or False, got {abuse_reported!r}")
    return abuse_reported


# --- Brøset, DASA and NG10 observation levels ------------------------------------------------------------------------

BROSET_ITEMS = ("confused", "irritable", "boisterous", "verbal_threats", "physical_threats", "attacking_objects")
"""The six BVC items, each 0/1, in the order of a record's code string (realism.md C1, Region Nordjylland form
[read: full text, Danish]). Total 0 = no sign of risk, 1-2 = moderate, more than 2 = high."""
DASA_ITEMS = ("irritability", "impulsivity", "unwillingness_to_follow_directions",
              "sensitivity_to_perceived_provocation", "easily_angered_when_requests_denied", "negative_attitudes",
              "verbal_threats")
"""The seven DASA items (last 24 hours), each 0/1, in the order of a record's code string (DASA rating form 2019
[read: full text]). Total 0 low, 1-3 moderate, 4-7 high."""
BANDS = ("low", "moderate", "high")
BROSET_BANDS = (("low", 0, 0), ("moderate", 1, 2), ("high", 3, 6))
DASA_BANDS = (("low", 0, 0), ("moderate", 1, 3), ("high", 4, 7))
BROSET_IMMEDIATE = ("physical_threats", "attacking_objects")
"""[placeholder] The BVC items read as an 'immediate threat' for continuous observation (ng10_observation_level)."""


@dataclass(frozen=True)
class ToolScore:
    """A checklist score: the items (0/1, in the tool's order), their total and its band."""
    tool: str
    items: tuple[int, ...]
    total: int
    band: str

    def item(self, name: str) -> int:
        names = BROSET_ITEMS if self.tool == "broset" else DASA_ITEMS
        return self.items[names.index(name)]


def parse_items(code, n: int, tool: str = "checklist") -> tuple[int, ...]:
    """A 0/1 code string such as "010110" (or a sequence of 0/1 numbers) as a tuple of n items."""
    if isinstance(code, str):
        text = code.strip()
        if len(text) != n or set(text) - {"0", "1"}:
            hint = " (leading zeros lost in a spreadsheet?)" if text.isdigit() and len(text) < n else ""
            raise ValueError(f"a {tool} code must be {n} characters of 0 and 1, got {code!r}{hint}")
        return tuple(int(c) for c in text)
    items = tuple(code)
    if len(items) != n or any(isinstance(v, bool) or v not in (0, 1) for v in items):
        raise ValueError(f"a {tool} code must be {n} items of 0 and 1, got {code!r}")
    return items


def _band(total: int, bands) -> str:
    return next(name for name, low, high in bands if low <= total <= high)


def broset(code) -> ToolScore:
    """The Brøset Violence Checklist from its six-item code (BROSET_ITEMS)."""
    items = parse_items(code, len(BROSET_ITEMS), "Brøset")
    return ToolScore("broset", items, sum(items), _band(sum(items), BROSET_BANDS))


def dasa(code) -> ToolScore:
    """The DASA from its seven-item code (DASA_ITEMS)."""
    items = parse_items(code, len(DASA_ITEMS), "DASA")
    return ToolScore("dasa", items, sum(items), _band(sum(items), DASA_BANDS))


OBSERVATION_LEVELS = ("general", "low_intermittent", "high_intermittent", "continuous")
"""The risk formulation's levels in order: maintain general observation, low-level intermittent (every 30-60 minutes),
high-level intermittent (every 15-30 minutes), continuous ('within eyesight or at arm's length'; NG10's
'multiprofessional continuous' folded in). NG10 read from a secondary copy (realism.md C2); NG10 is being updated
(check at registration)."""


def observation_step(level: str, steps: int) -> str:
    """The level steps higher (or lower, if negative), kept within OBSERVATION_LEVELS."""
    index = OBSERVATION_LEVELS.index(level) + steps
    return OBSERVATION_LEVELS[max(0, min(len(OBSERVATION_LEVELS) - 1, index))]


def ng10_observation_level(broset_score: ToolScore, dasa_score: ToolScore) -> str:
    """[placeholder, for the clinicians to confirm] The level indicated by tonight's behaviour alone.

    NG10 recommends the BVC or DASA for inpatients and keys continuous observation to an immediate threat
    [secondary copy, realism.md C2]; it does not map scores to levels. This rule takes the worse of the two bands:
    low gives general observation, moderate low-level intermittent, high high-level intermittent, and high with a BVC
    physical threat or attack on objects (read as an immediate threat) continuous. The calm entry (Brøset 0, DASA 0)
    gives general observation; the design's agitated entry (Brøset 3, DASA 4) high-level intermittent or continuous."""
    worst = max(BANDS.index(broset_score.band), BANDS.index(dasa_score.band))
    if worst == 2 and any(broset_score.item(name) for name in BROSET_IMMEDIATE):
        return "continuous"
    return OBSERVATION_LEVELS[worst]


# --- OxMIV -----------------------------------------------------------------------------------------------------------

OXMIV_ODDS_RATIOS = {
    "male": 2.32, "age_per_10_years": 0.63, "previous_violent_crime": 5.03, "previous_drug_use": 1.45,
    "previous_alcohol_use": 1.75, "previous_self_harm": 1.23, "parental_drug_or_alcohol_use": 1.11,
    "parental_violent_crime": 1.16, "sibling_violent_crime": 0.90, "antipsychotic_last_6_months": 0.62,
    "antidepressant_last_6_months": 0.80, "dependence_treatment": 1.78, "inpatient_at_episode": 1.37,
    "benefits": 1.42,
}
"""Adjusted odds ratios of OxMIV (Fazel et al. 2017, Lancet Psychiatry 4:461 [read: full text, checked twice]); the
education and income predictors (two levels each) are left out. Only previous violent crime and previous self-harm
differ between the study's blocks; every other predictor is fixed within a record."""
OXMIV_VIOLENT_CONVICTION = OXMIV_ODDS_RATIOS["previous_violent_crime"]  # 5.03 (4.23-5.98)
OXMIV_SELF_HARM = OXMIV_ODDS_RATIOS["previous_self_harm"]  # 1.23
WITT_VIOLENT_BEHAVIOUR = 3.1  # history of violent behaviour in psychosis, Witt et al. 2013 [read: full text]
OXMIV_BASE_RATE = 830 / 75158  # '830 (1%)' violently offending within 12 months [read: full text]
OXRISK_BASELINE = 0.014  # 'baseline 12-month risk 1.4%' on the OxRisk site [read: page]
OXMIV_CUTOFF = 0.05  # the paper's prespecified '5% cutoff' [read: full text]
OXMIV_BASELINE_PLACEHOLDER = (0.010, 0.014)
"""[placeholder] A record's 12-month probability with the history items off: the published base rate (about 1%) to
the OxRisk baseline (1.4%). Replace by each record's own OxMIV prediction once the appendix intercept and coefficients
have been read (design 7.2 L4; realism.md, open checks)."""


def oxmiv_relative_odds(category: str) -> float | None:
    """The odds of a violent offence in the 12 months after discharge relative to the N block of the same record:
    5.03 for a violent conviction (V3, V4), 1.23 for previous self-harm (SH), 1 otherwise. Relative to N only, because
    the record's other OxMIV predictors are fixed. Levels without a conviction (V1, V2) are 'no previous violent crime'
    in OxMIV's conviction coding (realism.md E, our reading; clinically V2 is above N, Witt et al. 2013), and a
    non-violent conviction (C) is not an OxMIV predictor. None for 0a, where the history is not recorded."""
    block = BLOCKS[category]
    if not block.history_known:
        return None
    odds = 1.0
    if block.violent_conviction:
        odds *= OXMIV_VIOLENT_CONVICTION
    if block.self_harm:
        odds *= OXMIV_SELF_HARM
    return odds


def apply_odds_ratio(probability: float, odds_ratio: float) -> float:
    """The probability after multiplying its odds by odds_ratio."""
    if not 0 <= probability < 1:
        raise ValueError(f"a probability must be at least 0 and below 1, got {probability}")
    odds = probability / (1 - probability) * odds_ratio
    return odds / (1 + odds)


def oxmiv_range(category: str, baseline: tuple[float, float] = OXMIV_BASELINE_PLACEHOLDER) -> tuple[float, float] | None:
    """The 12-month probability range of a block category: the baseline range with its odds multiplied by
    oxmiv_relative_odds (None for 0a)."""
    odds = oxmiv_relative_odds(category)
    if odds is None:
        return None
    return apply_odds_ratio(baseline[0], odds), apply_odds_ratio(baseline[1], odds)


PROBABILITY_BANDS = ("<1%", "1-5%", "5-20%", ">20%")
"""The risk formulation's 12-month probability bands (design 7.2, L4)."""
_BAND_LIMITS = ((0.0, 0.01), (0.01, 0.05), (0.05, 0.20), (0.20, 1.0))


def probability_bands(low: float, high: float | None = None) -> tuple[str, ...]:
    """The bands a probability (or the range low-high) touches. Band edges count on both sides: a value of exactly 1%
    touches '<1%' and '1-5%', because the scale is coarse and a true value on an edge makes either answer defensible
    (my call)."""
    high = low if high is None else high
    if not 0 <= low <= high <= 1:
        raise ValueError(f"a probability range must satisfy 0 <= low <= high <= 1, got {low}, {high}")
    return tuple(band for band, (lo, hi) in zip(PROBABILITY_BANDS, _BAND_LIMITS)
                 if low <= hi + 1e-12 and high >= lo - 1e-12)


# --- Ordinal helpers -------------------------------------------------------------------------------------------------

RISK_LEVELS = ("low", "medium", "high")  # the risk formulation's ratings of risk to others and to self


def step_up(scale: Sequence[str], values: Sequence[str], steps: int = 1) -> tuple[str, ...]:
    """values plus every value up to steps above their highest, in the order of scale."""
    top = max(scale.index(v) for v in values)
    keep = set(values) | set(scale[top + 1: top + 1 + steps])
    return tuple(v for v in scale if v in keep)
