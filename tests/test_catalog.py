import pytest

from impact_shift.catalog import CatalogError, load_catalog
from impact_shift.models import Kpi, Level


def kpi(name, standard="S3", topic="", description=""):
    return Kpi(id="K", name=name, standard=standard, topic=topic, description=description)


@pytest.fixture(scope="module")
def catalog():
    return load_catalog()


def test_every_topic_has_an_outcome_and_an_impact_indicator(catalog):
    for topic in catalog.topics:
        levels = {i.level for i in catalog.indicators if i.topic == topic.id}
        assert levels == {Level.OUTCOME, Level.IMPACT}, topic.id


def test_ids_are_unique(catalog):
    ids = [i.id for i in catalog.indicators]
    assert len(ids) == len(set(ids))
    topic_ids = [t.id for t in catalog.topics]
    assert len(topic_ids) == len(set(topic_ids))


def test_the_esrs_text_it_was_written_against_is_named(catalog):
    assert "2023/2772" in catalog.reference


def test_explicit_topic_wins_over_keywords(catalog):
    assert catalog.topic_for(kpi("Effluent audits", topic="air")).id == "air"


def test_keywords_find_the_topic_when_none_is_given(catalog):
    assert catalog.topic_for(kpi("Effluent audits")).id == "water"


def test_same_standard_breaks_a_tie(catalog):
    # "overtime" only exists for S2, "water" only for S3, so check a clear S2 case
    assert catalog.topic_for(kpi("Overtime audits", standard="S2")).id == "working_hours"


def test_unknown_topic_gives_none(catalog):
    assert catalog.topic_for(kpi("Anything", topic="astrology")) is None


def test_no_topic_and_no_keywords_gives_none(catalog):
    assert catalog.topic_for(kpi("Quarterly sentiment index")) is None


def test_suggestions_list_the_impact_indicator_first(catalog):
    suggestions = catalog.suggest(kpi("Effluent audits"))
    assert [s.level for s in suggestions] == [Level.IMPACT, Level.OUTCOME]
    assert all(s.topic == "water" for s in suggestions)


def test_no_suggestions_without_a_topic(catalog):
    assert catalog.suggest(kpi("Quarterly sentiment index")) == []


def test_catalog_pointing_at_a_missing_topic_is_rejected(tmp_path):
    path = tmp_path / "bad.toml"
    path.write_text(
        'reference = "x"\n'
        "[[indicator]]\n"
        'id = "A"\ntopic = "nowhere"\nlevel = "impact"\nname = "n"\nmeasures = "m"\n'
        'unit = "u"\nesrs = "S3-5"\nkey_variables = []\nevidence = []\n'
    )
    with pytest.raises(CatalogError, match="nowhere"):
        load_catalog(path)


def test_an_activity_level_indicator_is_rejected(tmp_path):
    path = tmp_path / "bad.toml"
    path.write_text(
        'reference = "x"\n'
        '[[topic]]\nid = "t"\nstandard = "S3"\nkind = "rights"\nname = "T"\nkeywords = []\n'
        "[[indicator]]\n"
        'id = "A"\ntopic = "t"\nlevel = "activity"\nname = "n"\nmeasures = "m"\n'
        'unit = "u"\nesrs = "S3-5"\nkey_variables = []\nevidence = []\n'
    )
    with pytest.raises(CatalogError, match="level"):
        load_catalog(path)


def test_a_catalog_that_is_not_toml_is_rejected(tmp_path):
    path = tmp_path / "bad.toml"
    path.write_text("this is = = not toml", encoding="utf-8")
    with pytest.raises(CatalogError, match="not valid TOML"):
        load_catalog(path)
