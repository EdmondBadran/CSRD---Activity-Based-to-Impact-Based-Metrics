from impact_shift.catalog import load_catalog
from impact_shift.models import Impact, Kpi
from impact_shift.report import audit_lines, build_report, gap_lines
from impact_shift.scoring import rank

CATALOG = load_catalog()


def kpi(id, name, topic="water", standard="S3"):
    return Kpi(id=id, name=name, standard=standard, topic=topic)


def impact(topic="water", scale=3):
    return Impact(
        id="I1",
        name="River pollution",
        standard="S3",
        topic=topic,
        nature="actual",
        scale=scale,
        scope=2,
        irremediability=2,
    )


def gaps(kpis, impacts):
    return "\n".join(gap_lines(rank(impacts, 3), kpis, CATALOG))


def test_no_kpis_does_not_crash():
    assert "No KPIs" in "\n".join(audit_lines([], CATALOG))


def test_headline_splits_effort_from_results():
    kpis = [
        kpi("a", "Number of audits"),
        kpi("b", "Workers trained"),
        kpi("c", "Samples within legal limits"),
        kpi("d", "Households with safe drinking water"),
    ]
    text = "\n".join(audit_lines(kpis, CATALOG))
    assert "2 (50%) measure effort" in text
    assert "2 (50%) measure results" in text


def test_gap_when_only_an_activity_kpi_covers_a_material_topic():
    text = gaps([kpi("a", "Number of audits")], [impact()])
    assert "I1" in text
    assert "S3-WATER-2" in text


def test_no_gap_when_an_outcome_kpi_covers_the_topic():
    text = gaps([kpi("a", "Samples within legal limits")], [impact()])
    assert "Every material impact" in text


def test_an_unclear_kpi_does_not_close_a_gap():
    text = gaps([kpi("a", "Quarterly sentiment index")], [impact()])
    assert "a (unclear)" in text


def test_a_gap_on_a_topic_the_catalog_lacks_says_so():
    text = gaps([], [impact(topic="astrology")])
    assert "no catalog entry for topic 'astrology'" in text


def test_a_kpi_without_a_topic_is_told_to_set_one():
    text = "\n".join(audit_lines([kpi("a", "Number of audits", topic="")], CATALOG))
    assert "set a topic" in text


def test_non_material_impacts_leave_no_gap():
    text = gaps([], [impact(scale=1)])
    assert "Every material impact" in text


def test_full_report_has_every_section():
    text = build_report([kpi("a", "Number of audits")], [impact()], CATALOG, 3)
    for heading in (
        "## Where your KPIs sit",
        "## KPI by KPI",
        "## Impacts ranked by priority",
        "## Gaps",
        "## Key variables to collect",
    ):
        assert heading in text


def test_report_with_nothing_in_it():
    text = build_report([], [], CATALOG, 3)
    assert "No KPIs" in text
    assert "No impacts" in text


def test_a_mistyped_topic_is_called_unknown_not_missing():
    text = "\n".join(audit_lines([kpi("a", "Number of audits", topic="watr")], CATALOG))
    assert "unknown: watr" in text
    assert "'watr' is not in the catalog" in text
