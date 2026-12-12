from dataclasses import dataclass

from .models import Impact

# ESRS names the three dimensions of severity (scale, scope, irremediable character)
# but gives no formula. This tool takes the highest of the three, so one extreme
# dimension cannot be averaged away. The average only breaks ties when ranking.

# Placeholder on the 1-4 scale: 3 means "serious". A company sets its own.
DEFAULT_THRESHOLD = 3.0


@dataclass(frozen=True)
class ScoredImpact:
    impact: Impact
    severity: int
    average: float
    priority: float
    material: bool


def severity(impact):
    return max(impact.scale, impact.scope, impact.irremediability)


def average(impact):
    return (impact.scale + impact.scope + impact.irremediability) / 3


def priority(impact):
    sev = severity(impact)
    # ESRS 1: for a potential negative human rights impact, severity takes
    # precedence over likelihood. Other potential impacts are discounted.
    if impact.nature == "potential" and not impact.human_rights:
        return round(sev * impact.likelihood / 5, 2)
    return float(sev)


def rank(impacts, threshold=DEFAULT_THRESHOLD):
    scored = [
        ScoredImpact(i, severity(i), average(i), priority(i), priority(i) >= threshold)
        for i in impacts
    ]
    scored.sort(key=lambda s: (-s.priority, -s.average, -(s.impact.likelihood or 0), s.impact.id))
    return scored
