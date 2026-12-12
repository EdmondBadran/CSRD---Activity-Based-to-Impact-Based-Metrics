import pytest

from impact_shift.classify import classify
from impact_shift.models import Kpi, Level


def kpi(name, description="", **extra):
    return Kpi(id="K", name=name, standard="S3", description=description, **extra)


@pytest.mark.parametrize(
    "name, expected",
    [
        ("Number of supplier audits", Level.ACTIVITY),
        ("Hours of training per worker", Level.ACTIVITY),
        ("Community consultations held near mills", Level.ACTIVITY),
        ("Workers trained on chemical safety", Level.OUTPUT),
        ("Grievances received from communities", Level.OUTPUT),
        ("Audit findings remediated within 90 days", Level.OUTCOME),
        ("Community grievances resolved to complainant satisfaction", Level.OUTCOME),
        ("Effluent samples within legal limits", Level.OUTCOME),
        ("Share of households with safe drinking water near mills", Level.IMPACT),
        ("Reduction in waterborne illness cases", Level.IMPACT),
    ],
)
def test_levels(name, expected):
    assert classify(kpi(name)).level == expected


def test_a_result_beats_the_effort_that_produced_it():
    # mentions an audit, but what it counts is the finding that got fixed
    assert classify(kpi("Audit findings closed")).level == Level.OUTCOME


def test_activity_beats_output_when_both_appear():
    # coverage of the company's own audit programme is still the company's own work
    assert classify(kpi("% of mills audited")).level == Level.ACTIVITY


def test_cue_is_reported():
    assert classify(kpi("Number of supplier audits")).cue == "audits"


def test_description_is_read_too():
    result = classify(kpi("Engagement metric", description="Counts training sessions run"))
    assert result.level == Level.ACTIVITY


def test_no_cue_means_unclear_not_a_guess():
    result = classify(kpi("Quarterly stakeholder mood"))
    assert result.level is None
    assert result.cue == ""


def test_override_wins():
    result = classify(kpi("Number of audits", level_override=Level.IMPACT))
    assert result.level == Level.IMPACT
    assert result.cue == "set in input file"


@pytest.mark.parametrize("name", ["Number of fatalities", "Work-related fatality"])
def test_fatalities_are_an_outcome(name):
    assert classify(kpi(name)).level == Level.OUTCOME
