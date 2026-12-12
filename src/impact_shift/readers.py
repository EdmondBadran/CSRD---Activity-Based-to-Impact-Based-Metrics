import csv
import io
from pathlib import Path

from .models import Impact, Kpi, Level

STANDARDS = ("S2", "S3")


class InputError(ValueError):
    """Something is wrong in a user's CSV. The message says which file and row."""


def _decode(raw, path):
    try:
        return raw.decode("utf-8-sig")  # Excel adds a BOM
    except UnicodeDecodeError:
        pass
    try:
        return raw.decode("cp1252")  # what Excel's plain "CSV" save gives on Windows
    except UnicodeDecodeError:
        raise InputError(f"{path.name}: not UTF-8 or Windows-1252 text") from None


def _read_rows(path, required):
    path = Path(path)
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raise InputError(f"{path}: file not found") from None
    text = _decode(raw, path)

    # Excel in Europe saves with semicolons, so look at the header to decide
    first_line = text.split("\n", 1)[0]
    delimiter = max(",;\t", key=first_line.count)

    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if reader.fieldnames is None:
        return []
    reader.fieldnames = [h.strip().lower().replace(" ", "_") for h in reader.fieldnames]

    missing = [c for c in required if c not in reader.fieldnames]
    if missing:
        raise InputError(f"{path.name}: missing column(s): {', '.join(missing)}")

    rows = []
    for row in reader:
        row.pop(None, None)  # cells beyond the header
        values = {key: (value or "").strip() for key, value in row.items()}
        if not any(values.values()):
            continue
        rows.append((f"{path.name} row {reader.line_num}", values))
    return rows


def _standard(value, where):
    cleaned = value.upper().replace("ESRS", "").replace(" ", "")
    if cleaned not in STANDARDS:
        raise InputError(f"{where}: standard must be S2 or S3, got {value!r}")
    return cleaned


def _whole(value, field, where, low, high):
    try:
        number = int(value)
    except ValueError:
        number = None
    if number is None or not low <= number <= high:
        raise InputError(f"{where}: {field} must be a whole number from {low} to {high}, got {value!r}")
    return number


def _count(value, where):
    if not value:
        return None
    digits = value.replace(" ", "").replace("\u00a0", "").replace(",", "")
    if not digits.isdigit():
        raise InputError(f"{where}: people_affected must be a whole number, got {value!r}")
    return int(digits)


def _yes_no(value, field, where):
    lowered = value.lower()
    if lowered in ("yes", "y", "true", "1"):
        return True
    if lowered in ("no", "n", "false", "0", ""):
        return False
    raise InputError(f"{where}: {field} must be yes or no, got {value!r}")


def _level(value, where):
    if not value:
        return None
    try:
        return Level[value.upper()]
    except KeyError:
        raise InputError(f"{where}: level must be activity, output, outcome or impact, got {value!r}") from None


def _topic(value):
    return value.lower().replace(" ", "_")


def _check_id(values, seen, where):
    if not values["id"]:
        raise InputError(f"{where}: id is empty")
    if values["id"] in seen:
        raise InputError(f"{where}: duplicate id {values['id']!r}")
    seen.add(values["id"])


def read_kpis(path):
    kpis = []
    seen = set()
    for where, values in _read_rows(path, required=("id", "name", "standard")):
        _check_id(values, seen, where)
        kpis.append(
            Kpi(
                id=values["id"],
                name=values["name"],
                standard=_standard(values["standard"], where),
                topic=_topic(values.get("topic", "")),
                description=values.get("description", ""),
                level_override=_level(values.get("level", ""), where),
            )
        )
    return kpis


def read_impacts(path):
    required = ("id", "name", "standard", "topic", "nature", "scale", "scope", "irremediability")
    impacts = []
    seen = set()
    for where, values in _read_rows(path, required):
        _check_id(values, seen, where)

        nature = values["nature"].lower()
        if nature not in ("actual", "potential"):
            raise InputError(f"{where}: nature must be actual or potential, got {values['nature']!r}")

        # likelihood only means something for potential impacts
        likelihood = None
        if nature == "potential":
            likelihood = _whole(values.get("likelihood", ""), "likelihood", where, 1, 5)

        impacts.append(
            Impact(
                id=values["id"],
                name=values["name"],
                standard=_standard(values["standard"], where),
                topic=_topic(values["topic"]),
                nature=nature,
                scale=_whole(values["scale"], "scale", where, 1, 4),
                scope=_whole(values["scope"], "scope", where, 1, 4),
                irremediability=_whole(values["irremediability"], "irremediability", where, 1, 4),
                likelihood=likelihood,
                human_rights=_yes_no(values.get("human_rights", ""), "human_rights", where),
                people_affected=_count(values.get("people_affected", ""), where),
            )
        )
    return impacts
