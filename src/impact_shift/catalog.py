import re
import tomllib
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

from .models import Level


class CatalogError(ValueError):
    pass


@dataclass(frozen=True)
class Topic:
    id: str
    standard: str
    kind: str  # "rights" or "process"
    name: str
    keywords: tuple[str, ...]


@dataclass(frozen=True)
class Indicator:
    id: str
    topic: str
    level: Level
    name: str
    measures: str
    unit: str
    esrs: str
    key_variables: tuple[str, ...]
    evidence: tuple[str, ...]


@dataclass(frozen=True)
class Catalog:
    reference: str
    topics: tuple[Topic, ...]
    indicators: tuple[Indicator, ...]

    def topic(self, topic_id):
        for topic in self.topics:
            if topic.id == topic_id:
                return topic
        return None

    def topic_for(self, kpi):
        """The topic the user named, or the best keyword match, or None."""
        if kpi.topic:
            return self.topic(kpi.topic)

        text = f"{kpi.name} {kpi.description}".lower()
        best, best_hits = None, 0
        for topic in self.topics:
            # prefix match so "emission" also catches "emissions"
            hits = sum(1 for word in topic.keywords if re.search(rf"\b{re.escape(word)}", text))
            if hits and topic.standard == kpi.standard:
                hits += 0.5  # same standard wins a tie
            if hits > best_hits:
                best, best_hits = topic, hits
        return best

    def indicators_for(self, topic_id):
        found = [i for i in self.indicators if i.topic == topic_id]
        return sorted(found, key=lambda i: -i.level)  # impact first

    def suggest(self, kpi):
        topic = self.topic_for(kpi)
        return self.indicators_for(topic.id) if topic else []


def load_catalog(path=None):
    if path is None:
        text = files("impact_shift").joinpath("catalog.toml").read_text(encoding="utf-8")
    else:
        text = Path(path).read_text(encoding="utf-8")
    try:
        raw = tomllib.loads(text)
    except tomllib.TOMLDecodeError as problem:
        raise CatalogError(f"catalog is not valid TOML: {problem}") from None

    try:
        topics = tuple(
            Topic(t["id"], t["standard"], t["kind"], t["name"], tuple(t["keywords"]))
            for t in raw.get("topic", [])
        )
        indicators = tuple(_indicator(i) for i in raw.get("indicator", []))
        catalog = Catalog(raw.get("reference", ""), topics, indicators)
    except KeyError as missing:
        raise CatalogError(f"catalog entry is missing the field {missing}") from None

    _check(catalog)
    return catalog


def _indicator(entry):
    try:
        level = Level[entry["level"].upper()]
    except KeyError:
        raise CatalogError(f"indicator {entry.get('id')}: level must be outcome or impact, got {entry.get('level')!r}") from None
    return Indicator(
        id=entry["id"],
        topic=entry["topic"],
        level=level,
        name=entry["name"],
        measures=entry["measures"],
        unit=entry["unit"],
        esrs=entry["esrs"],
        key_variables=tuple(entry["key_variables"]),
        evidence=tuple(entry["evidence"]),
    )


def _check(catalog):
    topic_ids = {t.id for t in catalog.topics}
    for topic in catalog.topics:
        if topic.kind not in ("rights", "process"):
            raise CatalogError(f"topic {topic.id}: kind must be rights or process, got {topic.kind!r}")
    for indicator in catalog.indicators:
        if indicator.topic not in topic_ids:
            raise CatalogError(f"indicator {indicator.id} points at unknown topic {indicator.topic!r}")
        if indicator.level not in (Level.OUTCOME, Level.IMPACT):
            raise CatalogError(f"indicator {indicator.id}: level must be outcome or impact")
