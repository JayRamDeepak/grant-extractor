BASE = (
    "Extract grant details from the text in the user message. "
    "Use only what the text states. If a detail is not stated, return null. "
    "Never guess or infer a date or number."
)

PARTS = {
    "role": "You are a careful equity plan administrator.",
    # Made-up examples: never copy your evaluation samples into the prompt.
    "fewshot": (
        "Examples:\n"
        "'Lee got 80 units on 4 May 2023, vesting each quarter for 1 year.' -> "
        "grant_date 2023-05-04, shares 80, duration_months 12, frequency quarterly, cliff null\n"
        "'Lee will get options next spring.' -> every field null"
    ),
    "steps": (
        "First, in `reasoning`, briefly go through date, shares, duration, "
        "frequency and cliff, then fill in `grant`."
    ),
}

ACTIVE: tuple[str, ...] = ()  # add a part here once it improves the score


def build_system(parts: tuple[str, ...]) -> str:
    return "\n\n".join([BASE, *(PARTS[p] for p in parts)])
