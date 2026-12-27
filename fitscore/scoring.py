"""The decision is plain code: deterministic, testable and explainable."""

from .models import Decision, Judgement, Profile

POINTS = {"yes": 1.0, "partial": 0.5, "no": 0.0}
GO_SCORE = 70
NO_GO_SCORE = 40
MIN_COVERAGE = 0.7


def decide(profile: Profile, judgements: list[Judgement]) -> Decision:
    by_id = {j.criterion_id: j for j in judgements}
    known = [c for c in profile.criteria if by_id[c.id].answer != "unknown"]
    known_weight = sum(c.weight for c in known)
    total_weight = sum(c.weight for c in profile.criteria)

    score = (
        round(100 * sum(c.weight * POINTS[by_id[c.id].answer] for c in known) / known_weight) if known else 0
    )
    coverage = known_weight / total_weight
    blockers = [c.question for c in profile.criteria if c.dealbreaker and by_id[c.id].answer == "no"]
    open_questions = [
        c.question
        for c in profile.criteria
        if by_id[c.id].answer == "unknown" or (c.dealbreaker and by_id[c.id].answer == "partial")
    ]

    if blockers:
        verdict = "no-go"
    elif coverage < MIN_COVERAGE:
        verdict = "review"
    elif score < NO_GO_SCORE:
        verdict = "no-go"
    elif score >= GO_SCORE and not open_questions:
        verdict = "go"
    else:
        verdict = "review"

    return Decision(
        verdict=verdict,
        score=score,
        coverage=round(coverage, 2),
        blockers=blockers,
        open_questions=open_questions,
        judgements=[by_id[c.id] for c in profile.criteria],
    )
