from impact_shift.models import Impact
from impact_shift.scoring import priority, rank, severity


def impact(id="I", scale=2, scope=2, irremediability=2, nature="actual", likelihood=None, human_rights=False):
    return Impact(
        id=id,
        name=id,
        standard="S3",
        topic="water",
        nature=nature,
        scale=scale,
        scope=scope,
        irremediability=irremediability,
        likelihood=likelihood,
        human_rights=human_rights,
    )


def test_severity_is_the_highest_dimension():
    # a harm that can never be undone is severe even if it touches few people
    assert severity(impact(scale=1, scope=1, irremediability=4)) == 4


def test_actual_impact_priority_is_its_severity():
    assert priority(impact(scale=3, scope=2, irremediability=1)) == 3


def test_potential_human_rights_impact_is_not_discounted_by_likelihood():
    unlikely = impact(scale=4, nature="potential", likelihood=1, human_rights=True)
    assert priority(unlikely) == 4


def test_other_potential_impact_is_discounted_by_likelihood():
    unlikely = impact(scale=4, nature="potential", likelihood=2)
    assert priority(unlikely) == 1.6


def test_ranking_puts_the_extreme_single_dimension_first():
    narrow_but_permanent = impact("A", scale=4, scope=1, irremediability=1)
    broad_but_moderate = impact("B", scale=3, scope=3, irremediability=3)
    ranked = rank([broad_but_moderate, narrow_but_permanent])
    assert [r.impact.id for r in ranked] == ["A", "B"]


def test_equal_priority_is_split_by_the_average_of_the_three():
    wide = impact("wide", scale=3, scope=3, irremediability=3)
    narrow = impact("narrow", scale=3, scope=1, irremediability=1)
    assert [r.impact.id for r in rank([narrow, wide])] == ["wide", "narrow"]


def test_equal_everything_is_split_by_likelihood():
    likely = impact("likely", scale=3, nature="potential", likelihood=5, human_rights=True)
    unlikely = impact("unlikely", scale=3, nature="potential", likelihood=2, human_rights=True)
    assert [r.impact.id for r in rank([unlikely, likely])] == ["likely", "unlikely"]


def test_material_flag_includes_the_threshold_itself():
    ranked = rank([impact("on", scale=3), impact("under", scale=2)], threshold=3)
    assert {r.impact.id: r.material for r in ranked} == {"on": True, "under": False}


def test_nothing_to_rank():
    assert rank([]) == []
