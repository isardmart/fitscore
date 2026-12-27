"""What goes in, what the model judges, and what comes out."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Criterion(BaseModel):
    id: str = Field(pattern=r"^[a-z][a-z0-9_-]*$")
    question: str
    weight: float = Field(default=1, gt=0)
    dealbreaker: bool = False


class Profile(BaseModel):
    company: str
    about: str
    criteria: list[Criterion] = Field(min_length=1)


class Request(BaseModel):
    profile: Profile
    opportunity: str = Field(min_length=20, max_length=200_000)


class Judgement(BaseModel):
    """One answer from the model. It never produces the score or the verdict."""

    model_config = ConfigDict(extra="forbid")

    criterion_id: str
    answer: Literal["yes", "partial", "no", "unknown"]
    reason: str
    quote: str | None


class Judgements(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[Judgement]


class Decision(BaseModel):
    verdict: Literal["go", "review", "no-go"]
    score: int
    coverage: float
    blockers: list[str]
    open_questions: list[str]
    judgements: list[Judgement]
