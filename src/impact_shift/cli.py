import argparse
import sys
from pathlib import Path

from .catalog import CatalogError, load_catalog
from .readers import InputError, read_impacts, read_kpis
from .report import audit_lines, build_report, score_lines
from .scoring import DEFAULT_THRESHOLD, rank


def _audit(args, catalog):
    return "\n".join(audit_lines(read_kpis(args.kpis), catalog)) + "\n"


def _score(args, catalog):
    ranked = rank(read_impacts(args.impacts), args.threshold)
    return "\n".join(score_lines(ranked, args.threshold)) + "\n"


def _report(args, catalog):
    return build_report(read_kpis(args.kpis), read_impacts(args.impacts), catalog, args.threshold)


def _threshold(text):
    value = float(text)
    if not 0 <= value <= 4:
        raise argparse.ArgumentTypeError("must be between 0 and 4")
    return value


def _parser():
    parser = argparse.ArgumentParser(
        prog="impact-shift",
        description="Move ESRS S2/S3 reporting from activity KPIs to impact KPIs.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    # options every command shares
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("-o", "--output", help="write the Markdown here instead of printing it")
    common.add_argument("--catalog", help="use your own catalog.toml instead of the built-in one")

    audit = commands.add_parser("audit", parents=[common], help="classify KPIs and suggest impact-based ones")
    audit.add_argument("kpis", help="CSV with id, name, standard and optionally topic, description, level")
    audit.set_defaults(run=_audit)

    score = commands.add_parser("score", parents=[common], help="rank impacts by severity")
    score.add_argument("impacts", help="CSV with id, name, standard, topic, nature, scale, scope, irremediability")
    score.add_argument("--threshold", type=_threshold, default=DEFAULT_THRESHOLD, help="priority at which an impact counts as material (default 3)")
    score.set_defaults(run=_score)

    report = commands.add_parser("report", parents=[common], help="full report: audit, ranking, gaps, key variables")
    report.add_argument("--kpis", required=True)
    report.add_argument("--impacts", required=True)
    report.add_argument("--threshold", type=_threshold, default=DEFAULT_THRESHOLD)
    report.set_defaults(run=_report)

    return parser


def main(argv=None):
    args = _parser().parse_args(argv)
    try:
        catalog = load_catalog(args.catalog)
        text = args.run(args, catalog)
    except (InputError, CatalogError, OSError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2

    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        print(text, end="")
    return 0
