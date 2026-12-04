"""A small, deterministic reference-grounding checker.

It is intentionally conservative: a claim is supported only when a sufficiently
similar sentence appears in the reference and important details (numbers and
negation) agree.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from typing import Iterable


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "for", "from",
    "has", "have", "in", "is", "it", "of", "on", "or", "that", "the", "this",
    "to", "was", "were", "will", "with", "you", "your",
}
NEGATIONS = {"no", "not", "never", "cannot", "can't", "won't", "without", "doesn't", "don't"}


@dataclass
class ClaimVerdict:
    claim: str
    verdict: str
    evidence: str | None
    reason: str


def split_claims(answer: str) -> list[str]:
    """Split an answer into sentence/bullet claims."""
    chunks = re.split(r"(?:[.!?]+|\n+|\s*[-*]\s+)", answer)
    return [chunk.strip(" \t:-") for chunk in chunks if chunk.strip(" \t:-")]


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())
    return {word for word in words if word not in STOPWORDS}


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", text))


def _is_negated(text: str) -> bool:
    words = set(re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower()))
    return bool(words & NEGATIONS)


def _similarity(claim: str, sentence: str) -> float:
    claim_words = _tokens(claim)
    sentence_words = _tokens(sentence)
    if not claim_words:
        return 0.0
    return len(claim_words & sentence_words) / len(claim_words)


def check_claims(reference: str, answer: str, threshold: float = 0.72) -> list[ClaimVerdict]:
    """Return one verdict for each claim in *answer*.

    ``uncertain`` means the claim overlaps with the reference but contains a
    detail that the simple checker cannot safely establish.
    """
    reference_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", reference) if s.strip()]
    verdicts: list[ClaimVerdict] = []

    for claim in split_claims(answer):
        ranked = sorted(
            ((_similarity(claim, sentence), sentence) for sentence in reference_sentences),
            reverse=True,
        )
        score, evidence = ranked[0] if ranked else (0.0, None)
        if score < 0.35 or evidence is None:
            verdicts.append(ClaimVerdict(claim, "unsupported", None, "No close statement was found in the reference."))
        elif _numbers(claim) != _numbers(evidence):
            verdicts.append(ClaimVerdict(claim, "uncertain", evidence, "The claim and closest evidence contain different numbers."))
        elif _is_negated(claim) != _is_negated(evidence):
            verdicts.append(ClaimVerdict(claim, "uncertain", evidence, "The claim and closest evidence differ in negation."))
        elif score >= threshold:
            verdicts.append(ClaimVerdict(claim, "supported", evidence, f"{score:.0%} of the claim's meaningful words overlap."))
        else:
            verdicts.append(ClaimVerdict(claim, "uncertain", evidence, f"Only {score:.0%} of the claim's meaningful words overlap."))
    return verdicts


def _read_text(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main() -> None:
    parser = argparse.ArgumentParser(description="Check whether answer claims are grounded in a reference document.")
    parser.add_argument("reference", help="Path to the reference text file")
    parser.add_argument("answer", help="Path to the answer text file")
    args = parser.parse_args()
    print(json.dumps([asdict(v) for v in check_claims(_read_text(args.reference), _read_text(args.answer))], indent=2))


if __name__ == "__main__":
    main()
