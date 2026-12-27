"""Check which claims in an AI answer are supported by a reference text."""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

SUPPORTED = "SUPPORTED"
PARTIAL = "PARTIAL"
NOT_SUPPORTED = "NOT_SUPPORTED"

# Below this share of matching words, a claim is treated as unrelated.
MIN_OVERLAP = 0.4

NEGATIONS = {"not", "no", "never", "cannot"}
STOPWORDS = set(
    "a an the is are was were be been can may will you your we our i it its "
    "of to for in on at by with and or if that this get do does have has "
    "all any every from as".split()
)


@dataclass
class Result:
    """The verdict for one claim."""

    claim: str
    verdict: str
    reason: str
    evidence: str = ""


def split_sentences(text):
    """Split text into sentences, removing bullet and list markers."""
    text = re.sub(r"^\s*(?:[-*•]|\d+\.)\s+", "", text, flags=re.MULTILINE)
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [part.strip() for part in parts if part.strip()]


def tokenize(text):
    """Return lowercase words and numbers, with contractions expanded."""
    text = text.lower().replace("’", "'")
    text = text.replace("can't", "cannot").replace("won't", "will not")
    text = text.replace("n't", " not")
    text = re.sub(r"'s\b", "", text)
    text = re.sub(r"(?<=\d),(?=\d)", "", text)  # 1,000 -> 1000
    return re.findall(r"\d+(?:\.\d+)?|[a-z]+", text)


def stem(word):
    """Remove common endings so 'refunds' matches 'refund'."""
    for suffix in ("ing", "ed", "es", "s"):
        if suffix == "s" and word.endswith("ss"):
            continue
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)]
            break
    if word.endswith("e") and len(word) > 3:
        word = word[:-1]
    return word


def key_words(text):
    """Return the set of important words and numbers in a text."""
    ignored = STOPWORDS | NEGATIONS
    return {stem(word) for word in tokenize(text) if word not in ignored}


def has_negation(text):
    """Return True if the text contains a negative word."""
    return any(word in NEGATIONS for word in tokenize(text))


def check_claim(claim, policy_sentences):
    """Judge one claim against its closest policy sentence."""
    words = key_words(claim)
    if not words:
        return Result(claim, NOT_SUPPORTED, "Nothing checkable in this claim")

    evidence = max(policy_sentences, key=lambda s: len(words & key_words(s)))
    matched = words & key_words(evidence)
    missing = words - matched

    if len(matched) / len(words) < MIN_OVERLAP:
        return Result(claim, NOT_SUPPORTED, "No similar statement in the policy")

    if has_negation(claim) != has_negation(evidence):
        return Result(
            claim, NOT_SUPPORTED, "One says yes, the other says no", evidence
        )

    numbers = {word for word in words if word[0].isdigit()}
    missing_numbers = numbers & missing
    if missing_numbers:
        # Some numbers match: partly right. None match: wrong fact.
        verdict = PARTIAL if numbers & matched else NOT_SUPPORTED
        reason = "Number not in policy: " + ", ".join(sorted(missing_numbers))
        return Result(claim, verdict, reason, evidence)

    if missing:
        reason = "Not found in policy: " + ", ".join(sorted(missing))
        return Result(claim, PARTIAL, reason, evidence)

    return Result(claim, SUPPORTED, "All key words match", evidence)


def check_answer(reference, answer):
    """Return a list of Results, one for each sentence in the answer."""
    policy_sentences = split_sentences(reference)
    if not policy_sentences:
        raise ValueError("Reference text is empty")
    return [check_claim(c, policy_sentences) for c in split_sentences(answer)]


def print_results(results):
    """Print results in a readable format."""
    for result in results:
        print(f"[{result.verdict}] {result.claim}")
        print(f"    Why: {result.reason}")
        if result.evidence:
            print(f"    Closest policy text: {result.evidence}")


def main():
    """Read two text files and print a verdict for each claim."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", help="path to the policy text file")
    parser.add_argument("answer", help="path to the AI answer text file")
    args = parser.parse_args()

    reference = Path(args.reference).read_text(encoding="utf-8")
    answer = Path(args.answer).read_text(encoding="utf-8")
    print_results(check_answer(reference, answer))


if __name__ == "__main__":
    main()
