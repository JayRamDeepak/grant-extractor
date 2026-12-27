import os
from datetime import date

import ollama
from pydantic import BaseModel, Field, ValidationError

from prompts import ACTIVE, build_system

MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:4b")

class Vesting(BaseModel):
    duration_months: int | None = Field(description="Total vesting period in months")
    frequency: str | None = Field(description="How often units vest, e.g. yearly")
    cliff_months: int | None = Field(description="Cliff in months, only if stated")


class GrantDetails(BaseModel):
    grant_date: date | None = Field(description="Date the grant was made")
    shares: int | None = Field(description="Number of shares or units granted")
    vesting: Vesting | None = Field(description="Vesting terms")


class ReasonedGrant(BaseModel):  # used by the "steps" change
    reasoning: str
    grant: GrantDetails


class ExtractionError(Exception):
    """The reply was incomplete or did not match GrantDetails."""


def extract_grant(
    text: str,
    client: ollama.Client | None = None,
    parts: tuple[str, ...] = ACTIVE,
) -> GrantDetails:
    if not text.strip():
        raise ValueError("Input is empty")  # fail before spending money
    client = client or ollama.Client(timeout=300)
    model = ReasonedGrant if "steps" in parts else GrantDetails
    response = client.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": build_system(parts)},
            {"role": "user", "content": text},
        ],
        format=model.model_json_schema(),
        think=False,
        options={"temperature": 0, "num_predict": 800},
    )
    if response.done_reason != "stop":  # "length" means cut off
        raise ExtractionError(f"Incomplete reply (done_reason={response.done_reason})")
    raw = response.message.content
    try:
        result = model.model_validate_json(raw)
    except ValidationError as e:
        raise ExtractionError("Reply did not match the expected format") from e
    return result.grant if isinstance(result, ReasonedGrant) else result


if __name__ == "__main__":
    full = "Asha was granted 1,200 RSUs on 15 Jan 2026, vesting yearly over 4 years."
    no_date = "Asha was granted 1,200 RSUs, vesting yearly over 4 years."
    for sample in (full, no_date):
        print(sample)
        print(extract_grant(sample).model_dump_json(indent=2))
