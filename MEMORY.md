# impact-shift - decisions and roads not taken

Why the tool is the way it is, and what was deliberately rejected. Newest decisions last.

## "Impact" is defined by whose state a KPI describes, and judged by severity

**Decision.** A KPI is impact-based when it measures a condition of a named group of
people against a baseline. Whether an impact matters is judged by severity (scale, scope,
irremediable character), as in ESRS 1.

**Why.** The earlier attempt stalled because "impact" had no working definition. ESRS
already defines severity, so the tool borrows it instead of inventing a new notion.

**Rejected:** a single composite "impact score" per KPI - it hides which variable is
missing, which is the thing a reporting team needs to see. Inventing a custom definition -
nobody downstream would recognise it.

**To reverse this:** change the level questions in `classify.py` and the key variables in
`catalog.toml`.

## Four levels (activity, output, outcome, impact), reported as effort vs results

**Decision.** Keep four levels, but headline the split between effort (activity plus
output) and results (outcome plus impact).

**Why.** The line that matters for the transition is effort vs results. The extra levels
show a team how far each KPI is from the goal.

**Rejected:** a two-way activity/impact split - too coarse, a lost-time injury rate is
neither. A five-level logic model with inputs - inputs are not KPIs anyone reports here.

## The classifier is keyword rules with a visible cue, not a model

**Decision.** Ordered regex cues. The matched word is shown, no match means "unclear", and
a `level` column overrides it.

**Why.** It is reproducible, explainable in a review, and needs no network or key. A KPI
list is short enough that a person can fix the misses.

**Rejected:** an LLM classifier - not deterministic, needs an API key and sends KPI text out
of the building. A trained model - there is no labelled data.

**To reverse this:** replace the body of `classify()`. The `Classification` return type
stays.

## When cues clash, a result beats effort, and activity beats output

**Decision.** Check impact, then outcome, then activity, then output.

**Why.** "Audit findings closed" counts a result, so it is an outcome. "% of mills audited"
counts the company's own audit programme, so it stays activity even though it also reads
like coverage.

## Severity is the highest of the three dimensions

**Decision.** `severity = max(scale, scope, irremediability)`. The average only breaks ties.

**Why.** ESRS names the dimensions and gives no formula. Any one of them can make a harm
grave on its own (a death is grave even if one person is affected), so one extreme
dimension should not be averaged away.

**Rejected:** the mean - a permanent harm to a few people (4, 1, 1) averages to 2 and falls
under any sensible threshold. The product - non-linear and hard to explain. Weights - there
is no basis for choosing them.

**To reverse this:** change `severity()` in `scoring.py`.

## Potential human rights impacts are not discounted by likelihood

**Decision.** Priority equals severity for actual impacts and for potential human rights
impacts. Other potential impacts are discounted by likelihood over 5.

**Why.** ESRS 1 says severity takes precedence over likelihood for potential negative human
rights impacts. In S2 and S3 nearly every impact is a human rights impact, so the discounted
branch is rarely used. The sample data includes one case to show it.

## The materiality threshold is a placeholder of 3 on priority

**Decision.** Default 3 (serious on a 1-4 scale), applied to priority and settable with
`--threshold`.

**Why.** ESRS sets no threshold. Each company has to set its own, so the tool says so
instead of pretending 3 is right.

## Engagement and remedy are "process" topics, kept apart from rights topics

**Decision.** `kind = "process"` for community engagement and community grievances.

**Why.** They are disclosure requirements (S3-2, S3-3), not rights that people hold. Activity
KPIs cluster around them, so they stay in the catalog, but they are labelled for what they are.

## ESRS references live in the catalog and are pinned to Set 1

**Decision.** `esrs` is a data field and the catalog names Delegated Regulation (EU)
2023/2772.

**Why.** The EU's Omnibus simplification is revising the ESRS (as of December 2026), so
numbering and wording may change. Data is cheaper to update than code.

## Standard library only, CSV in and Markdown out

**Decision.** No runtime dependencies. The catalog is TOML, read with `tomllib`.

**Rejected:** pandas - heavy for tables of a few dozen rows. YAML for the catalog - needs a
dependency, and TOML is built in. A web interface - not what this project is for, and it can
sit on top of the same functions later.

## Built fresh on synthetic data

**Decision.** The sample company, KPIs and impacts are invented, and the code is written
from scratch.

**Why.** The repository is public, so nothing in it should come from real company data.

**Whose call.** Edmond chose the textile-mill, communities-near-mills setting.

## Negative impacts and impact materiality only

**Decision.** Positive impacts and financial materiality are out of scope and the report says so.

**Why.** Irremediable character does not apply to positive impacts, so the same formula
would be wrong for them. Financial materiality is a separate assessment.

**To reverse this:** add a `direction` column to impacts and a separate scoring path for positive ones.
