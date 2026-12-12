from collections import Counter

from .classify import classify
from .models import Level
from .scoring import rank


def _pct(part, whole):
    return f"{round(100 * part / whole)}%" if whole else "0%"


def _table(headers, rows):
    def cell(value):
        return str(value).replace("|", "/").replace("\n", " ")

    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(" --- " for _ in headers) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(cell(c) for c in row) + " |")
    return lines


def _label(level):
    return level.label if level is not None else "unclear"


def _indicator_text(indicator):
    return f"{indicator.id}: {indicator.name}"


def _topic_name(kpi, topic):
    if topic:
        return topic.name
    return f"unknown: {kpi.topic}" if kpi.topic else "no topic"


def audit_lines(kpis, catalog):
    results = [(kpi, classify(kpi)) for kpi in kpis]
    total = len(results)
    counts = Counter(c.level for _, c in results)

    lines = ["## Where your KPIs sit", ""]
    if not total:
        return lines + ["No KPIs were read from the file."]

    effort = counts[Level.ACTIVITY] + counts[Level.OUTPUT]
    result = counts[Level.OUTCOME] + counts[Level.IMPACT]
    lines += [
        f"{total} KPIs read. {effort} ({_pct(effort, total)}) measure effort (activity or output), "
        f"{result} ({_pct(result, total)}) measure results (outcome or impact), "
        f"{counts[None]} need a person to decide.",
        "",
    ]

    rows = [(level.label, counts[level], _pct(counts[level], total)) for level in Level]
    rows.append(("unclear", counts[None], _pct(counts[None], total)))
    lines += _table(["Level", "KPIs", "Share"], rows)

    lines += ["", "## KPI by KPI", ""]
    rows = []
    for kpi, classification in results:
        topic = catalog.topic_for(kpi)
        rows.append(
            (
                kpi.id,
                kpi.name,
                kpi.standard,
                _label(classification.level),
                f'"{classification.cue}"' if classification.cue else "-",
                _topic_name(kpi, topic),
                _next_step(kpi, classification.level, catalog),
            )
        )
    lines += _table(["ID", "KPI", "Std", "Level", "Matched on", "Topic", "Next step"], rows)
    return lines


def _next_step(kpi, level, catalog):
    if level == Level.IMPACT:
        return "already impact-based"
    suggestions = catalog.suggest(kpi)
    if not suggestions:
        if kpi.topic and catalog.topic(kpi.topic) is None:
            return f"topic '{kpi.topic}' is not in the catalog"
        if kpi.topic:
            return "no indicators for this topic yet"
        return "set a topic in the input file to get a suggestion"
    return _indicator_text(suggestions[0])


def score_lines(ranked, threshold):
    lines = ["## Impacts ranked by priority", ""]
    if not ranked:
        return lines + ["No impacts were read from the file."]

    lines += [f"Material means priority of at least {threshold:g} (a placeholder; set your own).", ""]
    rows = []
    for position, scored in enumerate(ranked, start=1):
        i = scored.impact
        rows.append(
            (
                position,
                i.id,
                i.name,
                i.standard,
                i.topic,
                i.nature,
                f"{i.scale}/{i.scope}/{i.irremediability}",
                scored.severity,
                f"{scored.priority:g}",
                "yes" if scored.material else "no",
                i.people_affected if i.people_affected is not None else "-",
            )
        )
    lines += _table(
        ["#", "ID", "Impact", "Std", "Topic", "Nature", "Scale/scope/irrem.", "Severity", "Priority", "Material", "People"],
        rows,
    )
    return lines


def gap_lines(ranked, kpis, catalog):
    on_topic = {}
    for kpi in kpis:
        topic = catalog.topic_for(kpi)
        if topic:
            on_topic.setdefault(topic.id, []).append((kpi, classify(kpi).level))

    def has_result_kpi(topic_id):
        return any(level is not None and level >= Level.OUTCOME for _, level in on_topic.get(topic_id, []))

    gaps = [s for s in ranked if s.material and not has_result_kpi(s.impact.topic)]

    lines = ["## Gaps: material impacts with no outcome or impact KPI", ""]
    if not gaps:
        return lines + ["Every material impact has at least one KPI that measures a result."]

    rows = []
    for scored in gaps:
        topic_id = scored.impact.topic
        today = ", ".join(f"{k.id} ({_label(level)})" for k, level in on_topic.get(topic_id, [])) or "nothing"
        indicators = catalog.indicators_for(topic_id)
        if indicators:
            add = _indicator_text(indicators[0])
            if len(indicators) > 1:
                add += f" (first step: {indicators[1].id})"
        else:
            add = f"no catalog entry for topic '{topic_id}'"
        rows.append((scored.impact.id, scored.impact.name, today, add))
    lines += _table(["Impact", "What it is", "Measured today", "Add"], rows)
    return lines


def variables_lines(kpis, ranked, catalog):
    """Key variables for every topic that a KPI or a material impact points at."""
    topic_ids = []
    for kpi in kpis:
        topic = catalog.topic_for(kpi)
        if topic and topic.id not in topic_ids:
            topic_ids.append(topic.id)
    for scored in ranked:
        if scored.material and scored.impact.topic not in topic_ids:
            topic_ids.append(scored.impact.topic)

    lines = ["## Key variables to collect", ""]
    shown = False
    for topic_id in topic_ids:
        topic = catalog.topic(topic_id)
        if topic is None:
            continue
        shown = True
        lines += [f"### {topic.name} ({topic.standard})", ""]
        for indicator in catalog.indicators_for(topic_id):
            lines += [
                f"**{indicator.id}** ({indicator.level.label}, ESRS {indicator.esrs}): {indicator.name}",
                "",
                f"- Measures: {indicator.measures}",
                f"- Unit: {indicator.unit}",
                f"- Variables: {'; '.join(indicator.key_variables)}",
                f"- Evidence: {'; '.join(indicator.evidence)}",
                "",
            ]
    if not shown:
        lines.append("No topics matched, so there is nothing to list.")
    return lines


def build_report(kpis, impacts, catalog, threshold):
    ranked = rank(impacts, threshold)
    lines = [
        "# impact-shift report",
        "",
        f"Catalog written against: {catalog.reference}.",
        "Only impact materiality is covered, and only negative impacts.",
        "",
    ]
    for section in (
        audit_lines(kpis, catalog),
        score_lines(ranked, threshold),
        gap_lines(ranked, kpis, catalog),
        variables_lines(kpis, ranked, catalog),
    ):
        lines += section + [""]
    return "\n".join(lines).rstrip() + "\n"
