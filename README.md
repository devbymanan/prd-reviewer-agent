# AI PRD Reviewer & Rating Agent

An automated Product Requirements Document (PRD) evaluator built with Streamlit and the Google GenAI SDK (`gemini-2.5-flash` / `gemini-2.5-pro`).

## Features
- **Multi-Format Input:** Upload `.pdf`, `.docx`, `.md`, or `.txt` PRDs, paste raw text, or test with the built-in sample PRD.
- **Structured Rubric Grading:** Scores 1–5 across 5 engineering and product dimensions using strict Pydantic JSON schemas.
- **Copy-Pasteable Rewrites:** Generates exact user stories, acceptance criteria, and edge-case specs for weak sections.
- **Exportable Reports:** Download the full review as a Markdown report or structured JSON.

## Local Setup (Windows PowerShell)
```powershell
pip install -r requirements.txt
streamlit run app.py
```
