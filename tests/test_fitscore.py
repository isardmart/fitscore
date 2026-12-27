import json
from pathlib import Path

from fastapi.testclient import TestClient

from fitscore.api import app
from fitscore.judge import check
from fitscore.models import Criterion, Judgement, Judgements, Profile, Request
from fitscore.scoring import decide

PROFILE = Profile(
    company="c",
    about="a",
    criteria=[
        Criterion(id="a", question="A?", weight=3),
        Criterion(id="b", question="B?", dealbreaker=True),
    ],
)


def answers(a: str, b: str) -> list[Judgement]:
    return [Judgement(criterion_id=i, answer=v, reason="", quote=None) for i, v in (("a", a), ("b", b))]


def test_dealbreaker_beats_a_high_score():
    decision = decide(PROFILE, answers("yes", "no"))
    assert (decision.verdict, decision.score, decision.blockers) == ("no-go", 75, ["B?"])


def test_missing_information_asks_for_review_instead_of_guessing():
    decision = decide(PROFILE, answers("unknown", "yes"))
    assert decision.verdict == "review"
    assert decision.open_questions == ["A?"]


def test_go_when_everything_fits():
    assert decide(PROFILE, answers("yes", "yes")).verdict == "go"


def test_validator_rejects_skipped_criteria_and_invented_quotes():
    request = Request(profile=PROFILE, opportunity="We need a portal built in React.")
    output = Judgements(items=[Judgement(criterion_id="a", answer="yes", reason="", quote="Budget 1M")])
    errors = check(request, output)
    assert len(errors) == 2


def test_sample_works_without_a_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    sample = json.loads((Path(__file__).parents[1] / "samples" / "request.json").read_text())
    response = TestClient(app).post("/api/decisions", json=sample)
    assert response.status_code == 200, response.text
    assert response.json()["verdict"] == "review"


def test_sample_is_read_as_utf8(monkeypatch):
    """Windows defaults to cp1252, which garbles accented company profiles."""
    calls = []
    original = Path.read_text

    def spy(self, *args, **kwargs):
        calls.append(kwargs.get("encoding"))
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", spy)
    TestClient(app).get("/api/sample")
    assert calls == ["utf-8"]
