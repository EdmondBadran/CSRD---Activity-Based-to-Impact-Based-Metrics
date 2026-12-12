import pytest

from impact_shift.readers import InputError, read_impacts, read_kpis
from impact_shift.models import Level

IMPACT_HEADER = "id,name,standard,topic,nature,scale,scope,irremediability,likelihood\n"


def write(tmp_path, text, name="in.csv", encoding="utf-8"):
    path = tmp_path / name
    path.write_text(text, encoding=encoding)
    return path


def test_reads_bom_and_semicolons(tmp_path):
    # what Excel produces on a European machine
    path = write(tmp_path, "id;name;standard\nK1;Number of audits;S2\n", encoding="utf-8-sig")
    kpis = read_kpis(path)
    assert [k.id for k in kpis] == ["K1"]
    assert kpis[0].standard == "S2"


def test_standard_variants_normalise(tmp_path):
    path = write(tmp_path, "id,name,standard\nA,x,s2\nB,y,ESRS S2\nC,z, S3 \n")
    assert [k.standard for k in read_kpis(path)] == ["S2", "S2", "S3"]


def test_unknown_standard_names_the_row(tmp_path):
    path = write(tmp_path, "id,name,standard\nK1,x,S2\nK2,y,S1\n")
    with pytest.raises(InputError, match=r"row 3.*S1"):
        read_kpis(path)


def test_header_only_returns_empty(tmp_path):
    path = write(tmp_path, "id,name,standard\n")
    assert read_kpis(path) == []


def test_empty_file_returns_empty(tmp_path):
    assert read_kpis(write(tmp_path, "")) == []


def test_missing_column_is_named(tmp_path):
    path = write(tmp_path, "id,name\nK1,x\n")
    with pytest.raises(InputError, match="standard"):
        read_kpis(path)


def test_level_column_becomes_override(tmp_path):
    path = write(tmp_path, "id,name,standard,level\nK1,x,S3,Outcome\nK2,y,S3,\n")
    kpis = read_kpis(path)
    assert kpis[0].level_override == Level.OUTCOME
    assert kpis[1].level_override is None


def test_bad_level_is_an_error(tmp_path):
    path = write(tmp_path, "id,name,standard,level\nK1,x,S3,huge\n")
    with pytest.raises(InputError, match="row 2.*level"):
        read_kpis(path)


def test_score_out_of_range_names_the_row(tmp_path):
    path = write(tmp_path, IMPACT_HEADER + "I1,x,S3,water,actual,7,2,2,\n")
    with pytest.raises(InputError, match=r"row 2.*scale"):
        read_impacts(path)


def test_text_in_number_column_is_an_error(tmp_path):
    path = write(tmp_path, IMPACT_HEADER + "I1,x,S3,water,actual,3,many,2,\n")
    with pytest.raises(InputError, match=r"row 2.*scope"):
        read_impacts(path)


def test_potential_impact_needs_likelihood(tmp_path):
    path = write(tmp_path, IMPACT_HEADER + "I1,x,S3,water,potential,3,3,3,\n")
    with pytest.raises(InputError, match="likelihood"):
        read_impacts(path)


def test_actual_impact_ignores_likelihood(tmp_path):
    path = write(tmp_path, IMPACT_HEADER + "I1,x,S3,water,actual,3,3,3,4\n")
    assert read_impacts(path)[0].likelihood is None


def test_human_rights_and_people_columns(tmp_path):
    path = write(
        tmp_path,
        "id,name,standard,topic,nature,scale,scope,irremediability,human_rights,people_affected\n"
        "I1,x,S3,water,actual,3,3,3,yes,12 000\n",
    )
    impact = read_impacts(path)[0]
    assert impact.human_rights is True
    assert impact.people_affected == 12000


def test_missing_file_is_a_clean_error(tmp_path):
    with pytest.raises(InputError, match="not found"):
        read_kpis(tmp_path / "nope.csv")


def test_duplicate_ids_are_an_error(tmp_path):
    path = write(tmp_path, "id,name,standard\nK1,x,S2\nK1,y,S3\n")
    with pytest.raises(InputError, match=r"row 3.*duplicate"):
        read_kpis(path)


def test_topic_is_lowercased_with_underscores(tmp_path):
    path = write(tmp_path, "id,name,standard,topic\nK1,x,S3,Community Health\n")
    assert read_kpis(path)[0].topic == "community_health"
