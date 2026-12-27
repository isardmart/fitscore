# fitscore

Should we pursue this request for proposals, lead or project? Describe your company and what matters to you, paste the opportunity, and get **go**, **review** or **no-go**, with the evidence behind each point.

![Decision screen](docs/screenshot.png)

## Features

- **The model judges, code decides.** Claude answers one question per criterion. The score and verdict come from plain code, so the same answers always give the same decision.
- **Weighted criteria and dealbreakers.** A failed dealbreaker means no-go, whatever the score.
- **"Unknown" is allowed.** Missing information becomes a question to ask the client instead of a guess.
- **Quoted evidence.** Every yes, partial or no must quote the opportunity, and the quote is checked against the text.
- **Web interface and API.** React front end, FastAPI back end.
- **Demo mode.** The bundled sample runs without an API key.

## How a decision is made

For each criterion Claude answers `yes` (1 point), `partial` (0.5), `no` (0) or `unknown`.

- **Score**: weighted average of the answered criteria, from 0 to 100.
- **Coverage**: share of the total weight that could be answered.

The verdict is the first rule that applies:

| Condition | Verdict |
|---|---|
| A dealbreaker is answered `no` | no-go |
| Coverage below 70% | review |
| Score below 40 | no-go |
| Score 70 or more, with no open questions | go |
| Anything else | review |

Open questions are the `unknown` criteria and any dealbreaker answered `partial`. The thresholds are in `fitscore/scoring.py`; tune them against decisions whose outcome you already know.

The bundled sample gives **review**, score 75, coverage 89%: the stack, budget and support terms fit, the timeline does not, and references are unknown.

## Quick start

Requires Python 3.11 or later and Node.js (tested with Node 24).

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
cd web
npm install
npm run build
cd ..
uvicorn fitscore.api:app
```

macOS / Linux:

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
pytest
(cd web && npm install && npm run build)
uvicorn fitscore.api:app
```

Open http://localhost:8000 and press **Assess**.

For front-end development, keep the API running and run `npm run dev` inside `web/`; Vite forwards `/api` to port 8000.

## Demo mode and live mode

Without `ANTHROPIC_API_KEY`, only the unchanged sample works, replaying a stored response. **It was written by hand; it is not model output.** If you edit the text, the app asks for a key.

To assess your own opportunities, set the key before starting the server (`$env:ANTHROPIC_API_KEY = "..."` in PowerShell, `export ANTHROPIC_API_KEY=...` in bash). The application does not load `.env` files itself.

| Variable | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | empty | Enables live assessment |
| `LLM_MODEL` | `claude-opus-5-6` | Model to use |

## Using your own company and criteria

The web page lets you edit the opportunity text. The company profile and criteria are read from `samples/request.json`, so edit that file:

```json
{
  "profile": {
    "company": "Your company",
    "about": "Size, skills, languages, constraints.",
    "criteria": [
      { "id": "budget", "question": "Is the budget at least 50,000 EUR?", "weight": 2 },
      { "id": "support", "question": "Can we meet the support terms?", "weight": 1, "dealbreaker": true }
    ]
  },
  "opportunity": "Text of the request for proposals..."
}
```

Write each question so that "yes" is the favourable answer.

## API

| Method and path | Description |
|---|---|
| `GET /api/sample` | The sample request |
| `POST /api/decisions` | Takes a request shaped like the file above and returns verdict, score, coverage, blockers, open questions and judgements |
| `GET /docs` | Interactive API documentation |

The opportunity must be between 20 and 200,000 characters. Errors: `422` invalid request, `503` demo mode and not the sample, `502` the model gave no usable assessment.

## Docker

```bash
docker build -t fitscore .
docker run -p 8000:8000 -e ANTHROPIC_API_KEY fitscore
```

Build from a clean folder (without `web/node_modules`): there is no `.dockerignore`, so local modules would be copied into the image.

## Project layout

| Path | Contents |
|---|---|
| `fitscore/models.py` | Request, judgement and decision models |
| `fitscore/judge.py` | Claude prompt, quote check and demo replay |
| `fitscore/scoring.py` | Score and verdict rules |
| `fitscore/api.py` | API, and serves the built web app |
| `web/` | React and TypeScript interface |
| `samples/` | Sample request and stored response |

## Limits

- The opportunity is treated as untrusted input, and the model is told to ignore instructions inside it. That lowers the risk of prompt injection but does not remove it.
- A verified quote exists in the text, but may not support the answer. Read the evidence before acting.
- There is no authentication or rate limiting. Do not expose it with a live key as it is.
