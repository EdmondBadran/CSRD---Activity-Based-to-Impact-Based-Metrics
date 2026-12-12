# impact-shift

![tests](https://github.com/EdmondBadran/CSRD---Activity-Based-to-Impact-Based-Metrics/actions/workflows/tests.yml/badge.svg)

A small command-line tool for moving ESRS S2 and S3 reporting from **activity KPIs**
("we ran 40 audits") to **impact KPIs** ("the share of households near the mill with safe
drinking water went from 61% to 78%").

It does three things:

1. **Audits** a list of KPIs and says which ones measure effort and which measure results.
2. **Scores** value-chain impacts by severity, so you can see where impact KPIs matter most.
3. **Finds the gaps**: material impacts that nothing in your KPI list measures as a result,
   with a suggested replacement indicator and the variables you would need to collect.

The sample data is a made-up textile company, with the focus on communities living near its
mills (ESRS S3) and the workers inside them (ESRS S2). None of it is real company data.

## Why this exists

Most S2/S3 KPI lists count what the company did: audits done, workers trained,
consultations held, grievances received. Those are easy to collect and easy to report, but
they say nothing about whether people are better or worse off. Moving to impact-based
indicators keeps stalling on one question: what counts as an impact?

This project answers that in a way you can run, argue with, and change.

## What "impact" means here

The word is used in two ways, and mixing them up causes most of the confusion.

- In **ESRS**, an impact is any actual or potential effect on people or the environment.
  Impact materiality is judged by *severity*: scale, scope and irremediable character,
  plus likelihood for potential impacts. For a potential negative human rights impact,
  severity takes precedence over likelihood.
- In the **results chain** used by evaluators, "impact" is the top level: a lasting change
  in people's lives.

ESRS does not require impact-level KPIs. S2-5 and S3-5 cover the time-bound,
outcome-oriented targets a company has set, if any, and that is where this tool plugs in.
ESRS "outcome-oriented" describes targets and is not the same thing as the outcome level
below. The tool sorts every KPI onto four levels:

| Level | What it counts | Example |
| --- | --- | --- |
| activity | what the company did | number of effluent audits |
| output | what that work directly delivered | workers trained on chemical safety |
| outcome | a changed condition at the site or supplier | effluent samples within legal limits |
| impact | a changed condition in people's own lives | households with safe drinking water, against a baseline |

The test is *whose state does the KPI describe?* The company's effort, a supplier's
conditions, or the lives of the people affected.

### What an impact indicator needs

An indicator is impact-based when it has all of these. These are the key variables the
catalog lists for each indicator:

- a **named group of people** (residents downstream, dye-house workers), not a site or a process
- a **condition of theirs** that is measured (health, income, access, safety), not something the company did
- a **baseline and a date**, so a change can be shown
- a **comparison** where possible, such as a similar community away from the mill
- the three **severity dimensions**: scale, scope, irremediable character
- **evidence** that comes from the people themselves or from independent measurement

### Scoring severity

Each dimension is scored 1 to 4:

| Score | Scale (how grave for each person) | Scope (how widespread) | Irremediable character |
| --- | --- | --- | --- |
| 1 | minor, passing discomfort | a handful of people | easily reversed |
| 2 | noticeable harm to daily life | one hamlet or one work section | reversible within a year with effort |
| 3 | serious harm to health, income or dignity | a large part of a community or workforce | takes years to reverse |
| 4 | life-threatening, or loss of livelihood | whole communities or the whole workforce | cannot be put right (death, lost land, lasting contamination) |

Severity is the **highest** of the three. ESRS names the dimensions but gives no formula, and
an average would let a permanent harm to a few people hide behind two low scores. Likelihood
(1 to 5) only discounts potential impacts that are *not* human rights impacts. Priority is
severity, or severity times likelihood over five for those. An impact is flagged material at
priority 3 or above, which is a placeholder: set your own with `--threshold`.

## Install

Python 3.11 or newer. No runtime dependencies.

```
git clone https://github.com/EdmondBadran/CSRD---Activity-Based-to-Impact-Based-Metrics.git impact-shift
cd impact-shift
python -m venv .venv
```

Activate the environment (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate`
on macOS and Linux), then:

```
pip install .
```

## Use

Try it on the sample data first:

```
impact-shift audit data/sample_kpis.csv
impact-shift score data/sample_impacts.csv --threshold 3
impact-shift report --kpis data/sample_kpis.csv --impacts data/sample_impacts.csv -o report.md
```

`python -m impact_shift ...` works too. Every command accepts `-o file.md` and
`--catalog my_catalog.toml`.

### On your own data

1. Copy `data/sample_kpis.csv` and `data/sample_impacts.csv` and replace the rows with yours
   (the columns are described under [Input files](#input-files)).
2. Run `impact-shift report --kpis my_kpis.csv --impacts my_impacts.csv -o my_report.md`.
3. Open the Markdown file. Correct any KPI the classifier got wrong with the `level`
   column, set your own `--threshold`, and run it again.

A full run on the sample data is in [examples/sample_report.md](examples/sample_report.md).
The headline for the made-up company:

```
18 KPIs read. 11 (61%) measure effort (activity or output), 5 (28%) measure results
(outcome or impact), 2 need a person to decide.
```

and one of the four gaps it finds:

| Impact | Measured today | Add |
| --- | --- | --- |
| I03 Finishing plant expansion onto farmland without full compensation | K10 (activity) | S3-LAND-2: Displaced households with income and housing restored to at least their earlier level (first step: S3-LAND-1) |

### Input files

KPIs (`data/sample_kpis.csv`):

| Column | Required | Notes |
| --- | --- | --- |
| id, name, standard | yes | standard is S2 or S3 (`ESRS S2` and `s2` also work) |
| topic | no | a topic from the catalog, such as `water`. Without it the tool guesses from keywords |
| description | no | read along with the name when classifying |
| level | no | activity, output, outcome or impact. Overrides the guess |

Impacts (`data/sample_impacts.csv`):

| Column | Required | Notes |
| --- | --- | --- |
| id, name, standard, topic | yes | |
| nature | yes | `actual` or `potential` |
| scale, scope, irremediability | yes | whole numbers 1 to 4 |
| likelihood | for potential | whole number 1 to 5 |
| human_rights | no | yes or no |
| people_affected | no | shown in the ranking, not used in the score |

Files saved from Excel load fine, whether UTF-8 with a BOM, the plain Windows "CSV"
(Windows-1252), or semicolon-separated. A bad row stops with a
message naming the file and row.

## The catalog

`src/impact_shift/catalog.toml` is the working definition of impact. It holds 12 topics
(seven for S3, five for S2) and two indicators per topic, one outcome and one impact, each
with a unit, the closest ESRS disclosure requirement, the key variables and the evidence.
The topics are this tool's own grouping, not the ESRS sub-topic list. Edit it, or point
`--catalog` at your own.

Two topics, community engagement and community grievances, are marked `process`. ESRS asks
for them (S3-2, S3-3), and activity KPIs pile up around them, but they are not impacts.

## Limits

- **Keyword classifier.** It is a first pass and it shows the word it matched on. When
  nothing matches it says "unclear" instead of guessing. Use the `level` column to correct it.
- **Negative impacts only**, and **impact materiality only**. Positive impacts and financial
  materiality are not covered.
- **Not covered in the catalog:** Indigenous peoples' rights and communities' civil and
  political rights, both of which ESRS S3 also deals with.
- **The score is a convention.** The formula and the threshold are choices made here, not
  something ESRS prescribes.
- **ESRS references are pinned to Set 1** (Delegated Regulation (EU) 2023/2772) as it
  stood in December 2026. The EU's Omnibus simplification is revising the ESRS, so numbering
  and wording may change. That is why the references live in the catalog and not in the code.
- This is a working tool, not assurance or legal advice.

## Layout

```
src/impact_shift/
  models.py     Level, Kpi, Impact
  readers.py    CSV in, with row-level errors
  classify.py   KPI -> level, with the cue that decided it
  catalog.py    loads catalog.toml, finds a KPI's topic, suggests indicators
  catalog.toml  the topics and indicators
  scoring.py    severity, priority, ranking
  report.py     Markdown sections
  cli.py        the three commands
tests/          pytest
data/           synthetic sample inputs
```

Run the tests with `pip install -e ".[dev]"` and then `pytest`.

## Licence

MIT. See [LICENSE](LICENSE).
