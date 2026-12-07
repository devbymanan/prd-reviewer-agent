# AI PRD Reviewer & Rating Agent

An automated Product Requirements Document (PRD) evaluator built with Streamlit, Anthropic Claude, and Google Gemini.

New to Python? [BUILD_GUIDE.md](BUILD_GUIDE.md) walks through building, running and deploying this agent from scratch on Windows, with troubleshooting for every common error.

## Features
- **Dual AI Provider Support:** Switch between Claude (`claude-sonnet-4-6`, `claude-haiku-4-5-20251001`, `claude-opus-4-6`) and Gemini (`gemini-3.5-flash-lite`, `gemini-3.8-flash`, `gemini-4-hydrogen`) with automatic retry/fallback.
- **Multi-Format Input:** Upload `.pdf`, `.docx`, `.md`, or `.txt` PRDs, paste raw text, or test with the built-in sample PRD.
- **Structured Rubric Grading:** Scores 1–5 across 5 engineering and product dimensions using strict Pydantic schemas.
- **Copy-Pasteable Rewrites:** Generates exact user stories, acceptance criteria, and edge-case specs for weak sections.
- **Exportable Reports:** Download the full review as a Markdown report or structured JSON.

## Local Setup (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## API Keys
Add your keys to `.streamlit/secrets.toml` locally (git-ignored), or to **Advanced settings → Secrets** on Streamlit Community Cloud:

```toml
ANTHROPIC_API_KEY = "sk-ant-..."
GEMINI_API_KEY = "AIza..."
```

A Claude API key comes from the Claude Console (platform.claude.com) and is billed separately from a Claude Pro subscription. A Gemini key is free from Google AI Studio (aistudio.google.com). You can also paste either key into the sidebar at runtime.
