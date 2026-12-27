import json
import sys
from pathlib import Path

import ollama

from prompts import ACTIVE
from extract import ExtractionError, GrantDetails, extract_grant

FIELDS = ["grant_date", "shares", "duration_months", "frequency", "cliff_months"]
# Same meaning, different words. This changes only the scoring, not the model.
SYNONYMS = {"annual": "yearly", "annually": "yearly", "every year": "yearly",
            "semi-annually": "half-yearly", "semiannually": "half-yearly",
            "every month": "monthly", "every quarter": "quarterly"}


def flatten(grant: GrantDetails) -> dict:
    data = grant.model_dump(mode="json")
    vesting = data.pop("vesting") or {}
    data.update(vesting)
    freq = data.get("frequency")
    if freq:
        freq = freq.strip().lower()
        data["frequency"] = SYNONYMS.get(freq, freq)
    return {name: data.get(name) for name in FIELDS}


def evaluate(samples: list[dict], extract=extract_grant) -> None:
    correct = dict.fromkeys(FIELDS, 0)
    passed = 0
    for sample in samples:
        try:
            actual = flatten(extract(sample["text"]))
        except ExtractionError as e:
            print(f"#{sample['id']} failed: {e}")
            continue  # counts as wrong in every field
        wrong = []
        for name in FIELDS:
            if actual[name] == sample["expected"][name]:
                correct[name] += 1
            else:
                wrong.append(f"{name}: got {actual[name]!r}, want {sample['expected'][name]!r}")
        passed += not wrong
        if wrong:
            print(f"#{sample['id']} " + "; ".join(wrong))

    total = len(samples)
    print("\nPer-field accuracy (worst first)")
    for name in sorted(FIELDS, key=correct.get):
        print(f"  {name:16} {correct[name]}/{total} = {correct[name] / total:.0%}")
    print(f"Whole-record pass rate: {passed}/{total} = {passed / total:.0%}")


if __name__ == "__main__":
    samples = json.loads(Path("data/samples.json").read_text())
    client = ollama.Client(timeout=300)
    # API errors are not caught: a network problem must not look like a low score.
    parts = tuple(sys.argv[1:]) or ACTIVE  # e.g. evaluate.py role fewshot
    print("Prompt parts:", parts or "baseline")
    evaluate(samples, lambda text: extract_grant(text, client, parts))
