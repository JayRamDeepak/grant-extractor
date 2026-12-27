"""Run the evaluations, keep the changes that help, and write the results."""
import re
import subprocess
import sys
from pathlib import Path


def run(parts: tuple[str, ...]) -> tuple[int, int]:
    # "none" is not a real part: it forces a true baseline even if ACTIVE is set
    code = ("import sys, json, ollama; from pathlib import Path\n"
            "from evaluate import evaluate; from extract import extract_grant\n"
            "c = ollama.Client(timeout=300); p = tuple(sys.argv[1:])\n"
            "evaluate(json.loads(Path('data/samples.json').read_text()),"
            " lambda t: extract_grant(t, c, p))")
    out = subprocess.run([sys.executable, "-c", code, *parts],
                         capture_output=True, text=True, check=True).stdout
    print(out)
    passed, total = re.search(r"pass rate: (\d+)/(\d+)", out).groups()
    return int(passed), int(total)


def main() -> None:
    kept: tuple[str, ...] = ()
    baseline, total = run(kept)
    best = baseline
    log = [f"- baseline: {baseline}/{total}"]
    for part in ("role", "fewshot", "steps"):
        score, _ = run(kept + (part,))
        keep = score > best
        log.append(f"- + {part}: {score}/{total} ({'kept' if keep else 'reverted'})")
        if keep:
            kept, best = kept + (part,), score

    def edit(name: str, pattern: str, new: str) -> None:
        path = Path(name)
        path.write_text(re.sub(pattern, lambda _: new, path.read_text(), flags=re.M))

    edit("README.md", r"^\| Baseline.*$", f"| Baseline (qwen3.5:4b) | {baseline}/{total} |")
    edit("README.md", r"^\| Final.*$", f"| Final (qwen3.5:4b) | {best}/{total} |")
    edit("prompts.py", r"^ACTIVE: .*$", f"ACTIVE: tuple[str, ...] = {kept!r}")
    with open("prompt_log.md", "a") as f:
        f.write("\n## Evaluation runs\n" + "\n".join(log) + "\n")
    print("\n".join(log))


if __name__ == "__main__":
    main()
