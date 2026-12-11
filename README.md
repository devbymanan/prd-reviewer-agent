# PRD Assessment Agent

An AI agent that **validates** and **verifies** a Product Requirements Document (PRD), built with Python, Streamlit, Pydantic and the free Google Gemini API.

- **Validation** (are we building the right thing?): problem clarity, product-market fit, business value, customer alignment.
- **Verification** (is the document built right?): structural completeness, requirement clarity, acceptance criteria quality, metric measurability, internal consistency.

New to Python or AI? [BUILD_GUIDE.md](BUILD_GUIDE.md) is a step-by-step tutorial for recreating this agent from scratch on Windows, including the testing and iteration log.

## What the report contains

- **Completeness check:** the nine core sections (Problem Statement, Target Personas, User Stories, Functional Scope, Out-of-Scope, Success Metrics / KPIs, Dependencies, Risks, Rollout Plan), each scored 0-5, plus undefined edge cases and unaddressed user journeys.
- **Consistency and conflict detection:** timeline vs. scope, personas vs. user stories, KPIs vs. goals, scope vs. out-of-scope.
- **Ambiguity and scope audit:** vague claims, unquantified goals, missing acceptance criteria, each with a concrete rewrite.
- **Value and problem-solution alignment:** every feature mapped to a pain point and business objective, with feature creep, solution-first bias and low-value features flagged.
- **Verdict and prioritized findings:** Ready for Engineering Handoff, Needs Product Refinement, or Major Gaps / Re-scope Required, decided by fixed rules from the scores, plus P0-P3 findings with exact references and fixes.

## Files

| File | Purpose |
| --- | --- |
| `agent.py` | The agent: output template, system prompt, input checks, Gemini call, verdict rules, Markdown report |
| `app.py` | The Streamlit web page |
| `evaluate.py` | Runs the agent on the sample PRDs and checks it against the answer key |
| `samples/` | A flawed PRD with planted problems, its answer key, and a strong PRD |
| `tests/` | Offline unit tests (no API key needed) |
| `test_results/` | Saved test runs used in the testing and iteration log |
| `check_models.py` | Lists the Gemini models your key can use |

## Quick start (Windows PowerShell)

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Put your free Gemini key in `.streamlit/secrets.toml` (git-ignored) or in Streamlit Cloud's Secrets:

```toml
GEMINI_API_KEY = "your-key"
```

Run the offline tests with `python -m unittest discover -s tests -v`, and the live evaluation with `python evaluate.py`.
