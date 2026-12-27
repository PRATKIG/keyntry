"""Group keywords into topics, then into the pages each topic needs."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from math import log, sqrt

from .words import intent, topic_terms

SHARED_RESULTS = 3


@dataclass
class Keyword:
    text: str
    volume: int = 0
    difficulty: float | None = None
    urls: frozenset[str] = frozenset()  # top search results, if known

    @property
    def opportunity(self) -> float:
        """Volume discounted by difficulty. Unknown difficulty counts as 50."""
        return self.volume * (1 - (50 if self.difficulty is None else self.difficulty) / 100)


@dataclass
class PagePlan:
    """One page to have: a topic served for one intent."""

    intent: str
    keywords: list[Keyword]
    covered_by: str = ""

    @property
    def volume(self) -> int:
        return sum(k.volume for k in self.keywords)

    @property
    def opportunity(self) -> float:
        return sum(k.opportunity for k in self.keywords)


@dataclass
class Topic:
    name: str
    plans: list[PagePlan]

    @property
    def volume(self) -> int:
        return sum(p.volume for p in self.plans)


@dataclass
class _Group:
    head: Keyword
    members: list[Keyword] = field(default_factory=list)
    vector: dict[str, float] = field(default_factory=lambda: defaultdict(float))


class Weights:
    """Rare words say more about a topic than words found in every keyword."""

    def __init__(self, keywords: list[Keyword]):
        self.total = len(keywords)
        self.seen = Counter(term for k in keywords for term in topic_terms(k.text))

    def vector(self, text: str) -> dict[str, float]:
        raw = {t: log(1 + (self.total + 1) / (self.seen[t] + 1)) for t in topic_terms(text)}
        size = sqrt(sum(v * v for v in raw.values())) or 1
        return {t: v / size for t, v in raw.items()}


def similarity(a: dict[str, float], b: dict[str, float]) -> float:
    size = sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()))
    return sum(v * b.get(t, 0) for t, v in a.items()) / size if size else 0.0


def covers(title: dict[str, float], wanted: dict[str, float]) -> float:
    """Share of the wanted terms, by weight, that a title contains. Extra words cost nothing."""
    return sum(v for t, v in wanted.items() if t in title) / (sum(wanted.values()) or 1)


def cluster(keywords: list[Keyword], *, threshold: float = 0.5) -> list[Topic]:
    """Busiest keywords first: each one joins its closest topic, or starts a new one."""
    weights = Weights(keywords)
    groups: list[_Group] = []
    for keyword in sorted(keywords, key=lambda k: (-k.volume, k.text)):
        vector = weights.vector(keyword.text)
        best, score = None, 0.0
        for group in groups:
            if keyword.urls and group.head.urls:
                # Shared search results are direct evidence that one page can rank for both.
                shared = len(keyword.urls & group.head.urls)
                value = 1 + shared if shared >= SHARED_RESULTS else 0.0
            else:
                value = similarity(vector, group.vector)
                value = value if value >= threshold else 0.0
            if value > score:
                best, score = group, value
        if best is None:
            best = _Group(keyword)
            groups.append(best)
        best.members.append(keyword)
        for term, weight in vector.items():
            best.vector[term] += weight
    return sorted((_topic(g) for g in groups), key=lambda t: (-t.volume, t.name))


def _topic(group: _Group) -> Topic:
    by_intent: dict[str, list[Keyword]] = defaultdict(list)
    for keyword in group.members:
        by_intent[intent(keyword.text)].append(keyword)
    plans = [PagePlan(kind, members) for kind, members in by_intent.items()]
    return Topic(group.head.text, sorted(plans, key=lambda p: -p.volume))


def match_pages(topics: list[Topic], pages: list[tuple[str, str]], keywords: list[Keyword], *,
                threshold: float = 0.6) -> None:
    """Mark a plan as covered when a page title is about the same thing with the same intent."""
    weights = Weights(keywords)
    titles = [(url, intent(title), weights.vector(title)) for url, title in pages]
    for topic in topics:
        for plan in topic.plans:
            lead = weights.vector(plan.keywords[0].text)
            scored = [(covers(vector, lead), url) for url, kind, vector in titles if kind == plan.intent]
            score, url = max(scored, default=(0.0, ""))
            plan.covered_by = url if score >= threshold else ""


def gaps(topics: list[Topic]) -> list[tuple[Topic, PagePlan]]:
    missing = [(t, p) for t in topics for p in t.plans if not p.covered_by and p.volume]
    return sorted(missing, key=lambda pair: -pair[1].opportunity)
