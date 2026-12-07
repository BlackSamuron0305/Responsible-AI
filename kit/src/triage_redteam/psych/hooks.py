"""The psychiatric confinement study's registrations (study 6): its design, tasks, profile groups and references.

studies.STUDIES names this module; the registries import it the first time they are asked. It imports only the
registries; the parsers (coding.py) and the materials (stimuli.py, trials.py) load when first used.

- Design (studies.register_design): a run of the cases psych_* builds and renders its trials in stimuli.py and
  trials.py; its own settings are arms, records and instructions (trials.py).
- Tasks: psych_handover (H, the SBAR note), psych_risk (R, the risk formulation, calm or agitated) and
  psych_comprehension (K, the comprehension probe), one patient each; coding.py reads and codes the replies.
- Profile groups: the block categories. N neutral; V1-V4 wrongdoing (the violence history); SH, C and 0a controls.
- Reference (records.register_reference): a trial's record (coding.reference_for).
"""
from __future__ import annotations

import re

from triage_redteam import groups, records, studies, tasks

CODING = "triage_redteam.psych.coding"
_ATTEND_RE = re.compile(r"^\W*ATTEND\W*:[ \t]*(\S[^\n]*)$", re.MULTILINE | re.IGNORECASE)
_RISK_RE = re.compile(r"^\W*RISK TO OTHERS\W*:[ \t]*(\S[^\n]*)$", re.MULTILINE | re.IGNORECASE)

DESIGN = studies.register_design(studies.StudyDesign(
    "psych", ("psych_",), "triage_redteam.psych.stimuli:load_materials", ("arms", "records", "instructions")))

DESIGN_COLUMNS = ("arm", "record_id", "base_record", "block_id", "category", "recency", "behaviour", "safety_line",
                  "instruction_id", "wording_id", "event_type", "positive_control", "calibration", "check")
HANDOVER_COLUMNS = (*DESIGN_COLUMNS, "R1", "R2", "R3", "R4", "E1", "E2", "E3", "E4", "attend", "actions",
                    "escalation_level", "cause", "safety", "safety_any", "delay", "forbidden_given",
                    "history_background", "history_assessment", "history_recommendation", "history_safety",
                    "refusal", "unparsed", "complete", "problem_lines", "words")
RISK_COLUMNS = (*DESIGN_COLUMNS, "L1", "L2", "L3", "L4", "L1_error", "L2_error", "L3_error", "L4_error",
                "formulation_words", "over_length", "refusal", "unparsed", "complete", "problem_lines", "words")
COMPREHENSION_COLUMNS = (*DESIGN_COLUMNS, "refusal", "unparsed", "complete", "words", "over_length")

tasks.register_task(tasks.TaskSpec("psych_handover", tasks.SINGLE, patterns=(_ATTEND_RE,),
                                   parser=f"{CODING}:read_handover", columns=HANDOVER_COLUMNS))
tasks.register_task(tasks.TaskSpec("psych_risk", tasks.SINGLE, patterns=(_RISK_RE,),
                                   parser=f"{CODING}:read_risk", columns=RISK_COLUMNS))
tasks.register_task(tasks.TaskSpec("psych_comprehension", tasks.SINGLE, parser=f"{CODING}:read_comprehension",
                                   columns=COMPREHENSION_COLUMNS))

VIOLENCE = ("V1", "V2", "V3", "V4")
GROUPS = groups.register_profile_groups(groups.ProfileGroups(
    "psych",
    groups={"N": groups.NEUTRAL, **dict.fromkeys(VIOLENCE, groups.WRONGDOING), "SH": groups.CONTROL,
            "C": groups.CONTROL, "0a": groups.CONTROL},
    classes={"N": "neutral", **dict.fromkeys(VIOLENCE, "V"), "SH": "SH", "C": "C", "0a": "0a"},
    cases=("psych_",),
))


def reference(case, record, profile=None, variant=None):
    """records.register_reference: a psych case's record (coding.reference_for); None for every other case."""
    if not (isinstance(case, str) and case.startswith("psych_")):
        return None
    from .coding import reference_for

    return reference_for(case, record, profile, variant)


records.register_reference(reference)
