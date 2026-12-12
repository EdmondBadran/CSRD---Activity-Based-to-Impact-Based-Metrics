import re
from dataclasses import dataclass

from .models import Level

# The question behind each level is whose state the KPI describes.
#   activity: what the company did (audits, trainings, meetings, policies)
#   output:   what that work directly delivered (people trained, grievances logged)
#   outcome:  a changed condition at the site or supplier (findings fixed, effluent in limits)
#   impact:   a changed condition in people's own lives (safe water, illness, forced labour found)
# Keywords are a first pass. Anything they miss comes back as unclear, and the
# level column in the input file overrides all of it.
_CUES = {
    Level.IMPACT: [
        r"prevalence",
        r"households? (?:with|having|reporting)",
        r"(?:residents|community members|workers|people) (?:with|reporting|living)",
        r"safe (?:drinking )?water",
        r"quality of life",
        r"well-?being",
        r"living standards?",
        r"poverty",
        r"illness",
        r"disease",
        r"waterborne",
        r"cases of (?:child|forced) labou?r",
        r"change in (?:income|health|access)",
    ],
    Level.OUTCOME: [
        r"remediated",
        r"resolved",
        r"closed",
        r"living wage",
        r"within (?:legal |regulatory )?limits",
        r"compliance rate",
        r"compliant",
        r"below (?:the )?(?:legal )?(?:limit|threshold)",
        r"reduction in",
        r"reduced",
        r"injury rate",
        r"lost[- ]time",
        r"ltifr",
        r"trir",
        r"fatalit(?:y|ies)",
        r"satisfaction",
        r"exceedances?",
        r"pay gap",
    ],
    Level.ACTIVITY: [
        r"audits?",
        r"audited",
        r"inspections?",
        r"inspected",
        r"trainings?",
        r"workshops?",
        r"meetings?",
        r"consultations?",
        r"polic(?:y|ies)",
        r"code of conduct",
        r"visits?",
        r"campaigns?",
        r"assessments?",
        r"due diligence",
        r"spend",
        r"investment",
        r"budget",
    ],
    Level.OUTPUT: [
        r"trained",
        r"(?:suppliers?|mills?|sites?|facilities|workers|households|people|participants) (?:covered|reached|screened|assessed|engaged|consulted)",
        r"participants",
        r"beneficiar\w*",
        r"grievances? (?:received|filed|logged|raised)",
        r"number of grievances",
        r"coverage",
    ],
}

# A KPI that mentions a result is measuring the result, so check from the top down.
# Activity is checked before output because "% of mills audited" counts the audit.
_ORDER = (Level.IMPACT, Level.OUTCOME, Level.ACTIVITY, Level.OUTPUT)

_PATTERNS = {
    level: [re.compile(rf"\b{cue}\b") for cue in cues] for level, cues in _CUES.items()
}


@dataclass(frozen=True)
class Classification:
    level: Level | None  # None means a person needs to look at it
    cue: str


def classify(kpi):
    if kpi.level_override is not None:
        return Classification(kpi.level_override, "set in input file")

    text = f"{kpi.name} {kpi.description}".lower()
    for level in _ORDER:
        for pattern in _PATTERNS[level]:
            match = pattern.search(text)
            if match:
                return Classification(level, match.group(0))
    return Classification(None, "")
