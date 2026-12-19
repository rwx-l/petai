"""Five-way review experiment. No model provider, project history or skill edits."""

import argparse
import hashlib
import json
import math
import re
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
from time import perf_counter
from typing import TypedDict

from tailor import semantic

HERE = Path(__file__).parent
LABELS = ("keep", "modify", "split", "create", "local")
SHARED = {"modify", "split", "create"}


@dataclass(frozen=True)
class Case:
    pair: int
    label: str
    topic: str
    request: str
    action: str
    feedback: str
    rule: str
    reason: str

    def evidence(self) -> dict[str, str]:
        return {
            "request": self.request,
            "action": self.action,
            "feedback": self.feedback,
            "rule": self.rule,
        }

    def identifier(self) -> str:
        raw = json.dumps(self.evidence(), sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()[:8]

    def words(self) -> Counter[str]:
        return Counter(
            f"{role}/{token}"
            for role, field in self.evidence().items()
            for token in re.findall(r"\w+", field.casefold())
        )


def examples() -> list[Case]:
    base = [Case(i, *row) for i, row in enumerate(json.loads((HERE / "cases.json").read_text()))]
    contrasts: list[Case] = []
    for i, label, field, text, reason in json.loads((HERE / "contrasts.json").read_text()):
        assert field in ("rule", "feedback")
        assert label != base[i].label
        assert getattr(base[i], field) != text
        contrasts.append(replace(base[i], label=label, reason=reason, **{field: text}))
    assert [x.pair for x in contrasts] == list(range(5, 30))
    cases = base[5:] + contrasts
    assert Counter(x.label for x in cases) == dict.fromkeys(LABELS, 10)
    assert len({x.identifier() for x in cases}) == 50
    return cases


def cosine(a: list[float], b: list[float]) -> float:
    return math.sumprod(a, b) / (math.hypot(*a) * math.hypot(*b))


def nearest(scores: list[tuple[float, Case]], count: int) -> str:
    # A tie in votes goes to the closest member of a tied class.
    ranked = sorted(scores, key=lambda item: (-item[0], item[1].identifier()))
    return Counter(c.label for _, c in ranked[:count]).most_common(1)[0][0]


def lexical(test: Case, train: list[Case]) -> tuple[str, str]:
    # Fit both vocabulary and term frequencies without either version of this task.
    counts = [case.words() for case in train]
    df = Counter(word for words in counts for word in words)
    idf = {w: 1 + math.log((len(train) + 1) / (n + 1)) for w, n in df.items()}
    query = test.words()
    vector = [query[w] * weight for w, weight in idf.items()]
    matches = [
        (cosine(vector, [words[w] * weight for w, weight in idf.items()]), case)
        for case, words in zip(train, counts, strict=True)
    ]
    classes = {label: Counter[str]() for label in LABELS}
    for case, words in zip(train, counts, strict=True):
        classes[case.label].update(words)

    # Multinomial naive Bayes with uniform class prior and add-one smoothing.
    def likelihood(label: str) -> float:
        tokens = classes[label]
        size = tokens.total() + len(df)
        return sum(n * math.log((tokens[w] + 1) / size) for w, n in query.items() if w in df)

    return nearest(matches, 3), max(LABELS, key=likelihood)


def local(cases: list[Case]) -> dict[str, dict[str, str]]:
    texts = list(dict.fromkeys(text for case in cases for text in case.evidence().values()))
    vectors = {
        text: list(semantic.VECTOR.unpack(blob))
        for text, blob in zip(texts, semantic.encode(texts), strict=True)
    }
    output: dict[str, dict[str, str]] = {}
    for test in cases:
        train = [c for c in cases if c.pair != test.pair]
        word, bayes = lexical(test, train)
        scores = []
        brief = []
        for case in train:
            similarity = [
                cosine(vectors[a], vectors[b])
                for a, b in zip(test.evidence().values(), case.evidence().values(), strict=True)
            ]
            scores.append((sum(similarity) / 4, case))
            brief.append((sum(similarity[:2]) / 2, case))
        output[test.identifier()] = {
            "always_keep": "keep",
            "tfidf3": word,
            "bayes": bayes,
            "request_action3": nearest(brief, 3),
            "dense1": nearest(scores, 1),
            "dense3": nearest(scores, 3),
        }
    return output


class Metrics(TypedDict):
    correct: int
    pairs: int
    unwarranted_shared: int
    recall_counts: dict[str, int]
    matrix: dict[str, Counter[str]]


def metrics(cases: list[Case], predictions: dict[str, str]) -> Metrics:
    matrix = {label: Counter[str]() for label in LABELS}
    failures = set()
    unsafe = 0
    for case in cases:
        choice = predictions.get(case.identifier(), "missing")
        matrix[case.label][choice] += 1
        if case.label != choice:
            failures.add(case.pair)
        unsafe += int(case.label in ("local", "keep") and choice in SHARED)
    return {
        "correct": sum(matrix[label][label] for label in LABELS),
        "pairs": len({c.pair for c in cases} - failures),
        "unwarranted_shared": unsafe,
        "recall_counts": {label: matrix[label][label] for label in LABELS},
        "matrix": matrix,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--predictions",
        type=Path,
        help="Score recorded decisions instead of running local baselines.",
    )
    args = parser.parse_args()
    cases = examples()
    if args.predictions:
        results = json.loads(args.predictions.read_text())["predictions"]
    else:
        start = perf_counter()
        results = local(cases)
        print(json.dumps({"seconds": round(perf_counter() - start, 3), "predictions": results}))
        return
    for method in sorted({m for row in results.values() for m in row}):
        choices = {i: row[method] for i, row in results.items() if method in row}
        print(json.dumps({"method": method, **metrics(cases, choices)}))


if __name__ == "__main__":
    main()
