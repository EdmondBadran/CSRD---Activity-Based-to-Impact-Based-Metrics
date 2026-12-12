# impact-shift - what the system is

Present tense. What is true right now. No history, no justification: reasoning lives in
[MEMORY.md](MEMORY.md).

## Stack

- Python 3.11 or newer, standard library only at runtime (`csv`, `tomllib`, `argparse`,
  `dataclasses`, `importlib.resources`).
- pytest for tests. Packaged with setuptools, src layout, console script `impact-shift`.
- GitHub Actions runs pytest on Python 3.11 and 3.12.

## Folder structure

```
src/impact_shift/
  models.py     Level (activity < output < outcome < impact), Kpi, Impact
  readers.py    read_kpis, read_impacts, InputError (messages name file and row)
  classify.py   classify(kpi) -> Classification(level or None, cue)
  catalog.py    load_catalog, Catalog.topic_for / suggest / indicators_for
  catalog.toml  12 topics, 24 indicators, pinned to ESRS Set 1
  scoring.py    severity, priority, rank, DEFAULT_THRESHOLD
  report.py     Markdown sections and build_report
  cli.py        audit, score, report
tests/          one test file per module, plus the command line
data/           synthetic sample KPIs and impacts (textile mills)
examples/       sample_report.md, generated from data/
```

## Data model

```
Kpi     id, name, standard (S2|S3), topic, description, level_override
Impact  id, name, standard, topic, nature (actual|potential), scale, scope,
        irremediability (1-4), likelihood (1-5, potential only), human_rights,
        people_affected
Topic   id, standard, kind (rights|process), name, keywords
Indicator  id, topic, level (outcome|impact), name, measures, unit, esrs,
           key_variables, evidence
```

## Behaviour

- **Classification.** Regex cues are checked in the order impact, outcome, activity,
  output; the first match decides and is reported. No match gives level None ("unclear").
  A `level` column in the input overrides everything.
- **Topic lookup.** An explicit `topic` wins, and an unknown one gives None. Otherwise the
  topic with the most keyword hits wins, with a half-point bonus for the KPI's own standard.
- **Severity** is the highest of scale, scope and irremediability. **Priority** equals
  severity, except for a potential impact that is not a human rights impact, where it is
  severity times likelihood over 5. Material means priority at or above the threshold
  (default 3, a placeholder).
- **Ranking** sorts by priority, then the average of the three dimensions, then likelihood,
  then id.
- **Gaps.** A material impact is a gap when no KPI on its topic classifies as outcome or
  impact. An unclear KPI does not close a gap.
- **Input.** UTF-8 with or without BOM; comma, semicolon or tab, decided from the header
  line. Blank lines are skipped. Errors are `InputError` and the command line prints
  `error: ...` and exits 2.

## Status

- **Done:** the three commands, the catalog, sample data, sample report, tests, CI file.
- **Not done:** positive impacts, financial materiality, Indigenous peoples' rights and
  civil and political rights topics, mapping to the simplified ESRS.
- **Blocked:** nothing is pushed yet. The GitHub repository URL has to come from Edmond.
