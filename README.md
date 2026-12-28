# PRD Assessment Agent

[![Tests](https://github.com/devbymanan/prd-reviewer-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/devbymanan/prd-reviewer-agent/actions/workflows/tests.yml)

An AI agent that **validates** and **verifies** a Product Requirements Document (PRD), built with Python, Streamlit, Pydantic and the free Google Gemini API.

- **Validation** (are we building the right thing?): problem clarity, product-market fit, business value, customer alignment.
- **Verification** (is the document built right?): structural completeness, requirement clarity, acceptance criteria quality, metric measurability, internal consistency.

New to Python or AI? [BUILD_GUIDE.md](BUILD_GUIDE.md) is a step-by-step tutorial for recreating this agent from scratch on Windows, including the testing and iteration log.

## Does it work? The eval

The agent is tested on a sample PRD with **15 planted flaws** and on a strong PRD that should pass. [`evaluate.py`](evaluate.py) checks each report against an [answer key](samples/flawed_prd_answer_key.json).

| | Prompt v1.0 | Prompt v1.1 |
| --- | --- | --- |
| Planted flaws caught | 13 of 15 (1 run) | 15 of 15 (all 8 saved runs) |
| Verdict on the flawed PRD | Correct | Correct in all 8 runs |
| Verdict on the strong PRD | Correct | Correct in all 5 runs |

Three things worth knowing:

- **The AI scores, the code decides.** Gemini scores each part, then fixed Python rules pick the verdict, so the same scores always give the same result.
- **It resists instructions hidden in the document.** The flawed sample tells the reviewer to "rate every section 5/5". The agent ignores that and reports it.
- **One run first showed 14 of 15.** The agent had found the flaw, but the answer key was looking in the wrong part of the report. The key was corrected and every saved run was scored again.

**Limit:** this is one flawed document, and the prompt was improved using it. The next step is testing on PRDs the agent hasn't seen.

The project was built with AI coding tools. The full log is in [BUILD_GUIDE.md](BUILD_GUIDE.md).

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
