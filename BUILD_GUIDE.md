# Build an AI PRD Reviewer & Rating Agent: Step-by-Step Guide

Author: Manan · Last updated: December 8, 2026

## Introduction

This guide builds a working web app that reads a Product Requirements Document (PRD), scores it from 1 to 5 on five criteria, and writes ready-to-paste fixes. You need no prior coding experience. It runs on your own Windows PC and, optionally, on a free public website.

### What the finished agent does

- Accepts a PRD as a `.pdf`, `.docx`, `.md` or `.txt` file, as pasted text, or as a built-in sample.
- Sends the text to Google Gemini (a free AI model) together with a fixed scoring rubric.
- Forces the AI to answer in an exact structure, so every review has the same parts.
- Shows an overall score, a readiness status, strengths, blockers, missing sections, and a breakdown per criterion with evidence, the gap, and a rewrite you can copy.
- Lets you download the review as a Markdown report (`.md`) or raw data (`.json`).

### What you need

| Item | Why you need it | Cost |
| --- | --- | --- |
| Windows 10 or 11 PC | Every command in this guide is for Windows PowerShell | Already have |
| Internet connection | To download tools and to call the AI | Already have |
| Google account | To get a Gemini API key | Free |
| GitHub account | To store the code online and deploy it (Parts 7 and 8 only) | Free |

Plan on 1 to 2 hours the first time.

### The building blocks, in plain words

| Tool | What it is | What it does here |
| --- | --- | --- |
| Python | A programming language | Runs the whole app |
| Streamlit | A Python library | Turns a Python script into a web page with buttons and boxes |
| Gemini API | Google's AI, reached over the internet | Reads the PRD and writes the review |
| Pydantic | A Python library | Defines the exact shape the AI's answer must have, and checks it |
| pypdf, python-docx | Python libraries | Pull plain text out of PDF and Word files |
| Git and GitHub | Version control and a website that stores code | Keeps your code safe and feeds the free hosting service |
| Streamlit Community Cloud | Free hosting for Streamlit apps | Gives your agent a public web address |

### How to use this guide

1. Do the parts in order. Each one ends with a **Check**: do not move on until it passes.
2. Type commands into **PowerShell**, exactly as shown, one at a time. Press Enter after each.
3. Text in angle brackets, such as `<your-username>`, is a placeholder: replace it, brackets included.
4. If you see an error, search for its words in the Troubleshooting section.

### Versions this guide was tested with

Python 3.11.3, Streamlit 1.68.0, google-genai 3.7.0, Pydantic 2.14.4, pypdf 7.2.0, python-docx 1.2.0, and Git 2.55, on Windows 11. Newer versions usually work. If something breaks after an update, see "Pin the tested versions" in Troubleshooting.

## Part 1: Install the tools

You install three programs: Python (to run the app), Visual Studio Code (to create and edit files), and Git (to upload code later). Each takes about 5 minutes.

### 1.1 Open PowerShell

PowerShell is the Windows window where you type commands.

1. Click **Start**, type `PowerShell`, and click **Windows PowerShell**.
2. A dark blue or black window opens with a line ending in `>`. That is the prompt where you type.

After you install any program, **close every PowerShell window and open a new one**. An already-open window does not see newly installed programs.

### 1.2 Install Python

Use **Python 3.12**. Python 3.11, which this guide was tested on, works too. Avoid a Python version released in the last few months: some libraries need time to publish ready-made packages for it, and installs then fail with build errors.

1. Go to [python.org/downloads/windows](https://www.python.org/downloads/windows/).
2. Download and run the **Python install manager**. Accept the defaults.
3. Open a new PowerShell window and run:

```powershell
py install 3.12
```

4. If the install manager is not offered, download the **Windows installer (64-bit)** for Python 3.12 instead. On its first screen, **tick "Add python.exe to PATH"** at the bottom, then click **Install Now**.

This guide always starts Python with the `py` launcher and a version number, such as `py -3.12`. That picks the exact Python you installed, even if another program on your PC has its own copy of Python.

**Check:** in a new PowerShell window, run:

```powershell
py -3.12 --version
```

You should see `Python 3.12.x`. If you see "not recognized", restart the PC and try again; if it still fails, see Troubleshooting.

### 1.3 Install Visual Studio Code

1. Go to [code.visualstudio.com](https://code.visualstudio.com/) and download the Windows installer.
2. Run it. Keep the defaults, and keep **"Add to PATH"** ticked.

Use VS Code, not Notepad, to create the project files. VS Code shows the full file name, including the extension, and saves text in the encoding Python expects (UTF-8 without a hidden marker at the start).

**Check:** VS Code opens from the Start menu.

### 1.4 Install Git

You need Git only for Parts 7 and 8 (GitHub and the public website). You can install it now or later.

1. Go to [git-scm.com/download/win](https://git-scm.com/download/win) and download the 64-bit installer.
2. Run it and click **Next** on every screen. The defaults are correct.

**Check:** in a new PowerShell window, run:

```powershell
git --version
```

You should see `git version 2.x`.

## Part 2: Create the project folder and virtual environment

A virtual environment ("venv") is a private copy of Python inside your project folder. Libraries you install go into it, so they never clash with other programs on the PC.

### 2.1 Create the folder

Run these two commands. `$HOME` means your user folder, `C:\Users\<your-windows-name>`.

```powershell
mkdir $HOME\prd-reviewer-agent
```

```powershell
cd $HOME\prd-reviewer-agent
```

The prompt now ends in `prd-reviewer-agent>`. Every later command runs from this folder.

Why not the Desktop? On many PCs the Desktop is synced by OneDrive. OneDrive then tries to upload the thousands of small files in `venv`, which slows the PC and can lock files during installs.

### 2.2 Create the virtual environment

```powershell
py -3.12 -m venv venv
```

This creates a folder named `venv`. It takes about 30 seconds and prints nothing when it succeeds.

### 2.3 Activate it

```powershell
.\venv\Scripts\Activate.ps1
```

The prompt now starts with `(venv)`. That means `python` in this window is the project's private Python.

If you see **"running scripts is disabled on this system"**, Windows is blocking the activation script. Allow scripts you create yourself, answer `Y` when asked, then run the activate command again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

You can also skip activation altogether: type `.\venv\Scripts\python.exe` everywhere this guide says `python`.

### 2.4 Two rules for the rest of the guide

1. **Every new PowerShell window starts unactivated.** Run `cd $HOME\prd-reviewer-agent` and then `.\venv\Scripts\Activate.ps1` again before anything else.
2. **Always type `python -m pip` and `python -m streamlit`**, never plain `pip` or `streamlit`. The plain commands can belong to a different Python on the PC, and may install into the wrong place or fail with "Fatal error in launcher". The `python -m` form always uses the venv.

### 2.5 Open the folder in VS Code

```powershell
code .
```

VS Code opens with the project folder in the left sidebar. If it asks whether you trust the authors of the files, click **Yes**.

**Check:** with `(venv)` showing, run:

```powershell
python -c "import sys; print(sys.executable)"
```

The path printed must end in `prd-reviewer-agent\venv\Scripts\python.exe`. If it shows any other path, the venv is not active: repeat 2.3.

## Part 3: Get a free Gemini API key and store it safely

An API key is a password that lets your app use Google's AI. It is free for Gemini, but it is tied to your Google account, so anyone holding it can use up your free allowance.

### 3.1 Create the key

1. Go to [aistudio.google.com](https://aistudio.google.com/) and sign in with your Google account. Accept the terms if asked.
2. Click **Get API key** in the left menu, then **Create API key**. If it asks for a Google Cloud project, let it create one for you.
3. Click the copy button next to the new key. Keys start with `AIza` or `AQ.`.

What "free" means:

- No credit card is needed.
- Each model allows a limited number of requests per minute and per day. Going over returns an error with code `429`; wait a minute and try again.
- On the free tier, Google may use what you send to improve its products. Do not upload confidential company PRDs; use samples or public documents.
- If AI Studio says the service is not available in your country, the free API is not offered there.

### 3.2 Save the key in a secrets file

Streamlit reads keys from a file named `secrets.toml` inside a folder named `.streamlit`. Keeping the key there, and never inside `app.py`, means it never gets uploaded with your code (Part 4 sets that up).

1. In VS Code's left sidebar, hover over the project name and click the **New Folder** icon. Name it `.streamlit`, with the dot at the start.
2. Right-click the `.streamlit` folder, choose **New File**, and name it `secrets.toml`.
3. Type this single line, pasting your real key between the quotes:

```toml
GEMINI_API_KEY = "paste-your-key-here"
```

4. Press **Ctrl+S** to save.

The details matter:

- The name must be exactly `GEMINI_API_KEY`, in capitals.
- The key must sit inside straight double quotes, with no spaces inside the quotes.
- Replace the placeholder text completely. A leftover placeholder gives "API key not valid" later.
- Look at the bottom-right corner of VS Code: it must say **UTF-8**, not **UTF-8 with BOM**. If it says "with BOM", click it, choose **Save with Encoding**, then **UTF-8**. A BOM is an invisible marker at the start of the file; Streamlit cannot read the file with it and silently ignores your key.

Never create this file with PowerShell commands such as `Set-Content` or `Out-File`. In Windows PowerShell 5.1 they add the invisible BOM marker.

You can skip the file and paste the key into the app's sidebar each time instead. A key pasted there is not saved anywhere.

**Check:** with `(venv)` active, run this. It prints the setting names, never the key itself:

```powershell
python -c "import tomllib; print(list(tomllib.load(open('.streamlit/secrets.toml','rb'))))"
```

You should see `['GEMINI_API_KEY']`. An error mentioning "Invalid statement" at line 1, column 1 means the file has a BOM: re-save it as plain UTF-8.

## Part 4: Create the project files

The whole agent is four small files plus your secrets file. When this part is done, the folder looks like this:

```text
prd-reviewer-agent/
├── .streamlit/
│   └── secrets.toml     your API key (Part 3, never uploaded)
├── venv/                private Python (Part 2, never uploaded)
├── .gitignore           tells Git which files to keep private
├── app.py               the agent itself
├── README.md            a short description for GitHub
└── requirements.txt     the list of libraries to install
```

### How to create each file

1. In VS Code's sidebar, click an empty spot under the project name so no folder is selected. Then click the **New File** icon.
2. Type the exact file name, including the dot and extension, and press Enter.
3. Click the copy button on the code box below, paste into the file with **Ctrl+V**, and save with **Ctrl+S**.

Copy and paste; do not retype. Python uses the spaces at the start of each line to understand the code, so one missing space can break it. Check that each file sits in the main project folder, not inside `.streamlit` or `venv`.

### 4.1 requirements.txt

The libraries the app needs. `>=` means "this version or newer".

```text
streamlit>=1.40.0
google-genai>=1.0.0
anthropic>=0.50.0
pydantic>=2.0.0
pypdf>=5.0.0
python-docx>=1.1.0
```

`anthropic` is for the optional Claude provider. It is installed so the app starts, but you never need a Claude key to use Gemini.

### 4.2 .gitignore

The files Git must never upload. Create this file **before** Part 7, so the key and the venv are protected from the first upload.

```text
venv/
.streamlit/secrets.toml
__pycache__/
```

### 4.3 app.py

The agent itself. Part 5 explains what each section does.

````python
import os
import time
import streamlit as st
from google import genai
from google.genai import types
from anthropic import Anthropic
from pydantic import BaseModel, Field
from pypdf import PdfReader
import docx

# ==========================================
# 1. STRUCTURED OUTPUT SCHEMAS
# ==========================================
class CriterionScore(BaseModel):
    criterion: str = Field(description="Name of the evaluation dimension")
    score: int = Field(description="Strict integer score from 1 (Missing/Poor) to 5 (Production-Ready)")
    evidence_quote: str = Field(description="Direct quote or factual observation from the PRD justifying the score")
    gap_analysis: str = Field(description="Specific ambiguity, missing edge case, or weakness found")
    actionable_rewrite: str = Field(description="Concrete, copy-pasteable text, user story, or acceptance criteria to fix the gap")

class PRDReview(BaseModel):
    product_title: str = Field(description="Extracted title of the feature or product")
    overall_score: float = Field(description="Weighted average score out of 5.0, rounded to 1 decimal place")
    readiness_status: str = Field(description="Must be one of: 'Ready for Engineering', 'Needs Minor Edits', or 'Major Revision Required'")
    executive_summary: str = Field(description="Concise 3-sentence summary of overall quality and primary blockers")
    top_strengths: list[str] = Field(description="Top 2-3 things done well in the PRD")
    critical_blockers: list[str] = Field(description="Top 2-3 issues that would block engineers from building this immediately")
    criteria_breakdown: list[CriterionScore] = Field(description="Evaluation across all 5 core rubric criteria")
    missing_sections: list[str] = Field(description="List of standard PRD sections completely absent from the document")

# ==========================================
# 2. RUBRIC & SYSTEM INSTRUCTIONS
# ==========================================
SYSTEM_PROMPT = """
You are a Principal Product Manager and Staff Systems Architect reviewing a Product Requirements Document (PRD).
Your job is to rigorously evaluate the PRD, assign objective scores (1 to 5), and provide immediately actionable, copy-pasteable improvements.

Evaluate strictly across these 5 criteria:
1. Problem Statement & Success Metrics (KPIs): Is the user pain point backed by context, and are there measurable quantitative metrics (e.g., conversion rate, latency, adoption)?
2. User Personas & Scope Boundaries: Are target users clearly defined, along with explicit "In Scope" and "Out of Scope" / Non-Goals to prevent scope creep?
3. Functional Requirements & User Flows: Are user stories and acceptance criteria (Given/When/Then) unambiguous enough for an engineer to implement without guessing?
4. Edge Cases & Error States: Does the PRD account for empty states, network/API failures, permissions, rate limits, and invalid user inputs?
5. Non-Functional Requirements (NFRs): Are security, privacy/compliance, performance/latency targets, accessibility, and telemetry/analytics events specified?

Scoring Guide:
- 1: Missing or completely vague.
- 2: Mentioned briefly, but lacks actionable detail.
- 3: Covers the happy path, but misses edge cases or metrics.
- 4: Solid and clear, minor gaps remain.
- 5: Comprehensive, unambiguous, engineering-ready.

Rules:
- Never give generic advice like "add more edge cases." Write the actual edge cases and acceptance criteria in `actionable_rewrite`.
- Cite actual text or explicit omissions in `evidence_quote`.
- Calculate `overall_score` accurately as the average of the 5 criterion scores.
"""

SAMPLE_PRD = """# PRD: Smart Notification Digest

## 1. Problem Statement
Users complain they get too many push notifications from our app and are turning off notifications completely. We want to add a daily digest feature so they get fewer interruptions.

## 2. Goals
- Reduce notification fatigue.
- Keep users engaged with the app.

## 3. Requirements
- Add a toggle in Settings called "Daily Digest".
- When enabled, bundle non-urgent notifications and send them once a day at 8:00 AM.
- Urgent notifications (like password resets or direct messages) should still come through immediately.
- Users can tap the digest notification to open a summary screen in the app showing all bundled items.
"""

CLAUDE_MODELS = ["claude-sonnet-4-6", "claude-haiku-4-5-20251001", "claude-opus-4-6"]
GEMINI_MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-4-hydrogen"]

def get_secret(key_name: str) -> str:
    try:
        return st.secrets.get(key_name, os.environ.get(key_name, ""))
    except Exception:
        return os.environ.get(key_name, "")

def run_with_claude(api_key: str, model_name: str, prd_text: str) -> tuple[PRDReview, str]:
    client = Anthropic(api_key=api_key)
    response = client.messages.parse(
        model=model_name,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": f"Please review and rate the following PRD:\n\n{prd_text}"}
        ],
        output_format=PRDReview,
    )
    return response.parsed_output, model_name

def run_with_gemini(api_key: str, primary_model: str, prd_text: str) -> tuple[PRDReview, str]:
    client = genai.Client(api_key=api_key)
    models_to_try = [primary_model] + [m for m in GEMINI_MODELS if m != primary_model]
    last_error = None

    for model_name in models_to_try:
        for _ in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=f"Please review and rate the following PRD:\n\n{prd_text}",
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        response_mime_type="application/json",
                        response_schema=PRDReview,
                    ),
                )
                return PRDReview.model_validate_json(response.text), model_name
            except Exception as e:
                last_error = e
                if any(code in str(e) for code in ("503", "UNAVAILABLE", "429")):
                    time.sleep(1.5)
                    continue
                raise e

    raise RuntimeError(f"All Gemini models are temporarily busy. Last error: {last_error}")

# ==========================================
# 3. STREAMLIT UI CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="PRD Review & Rating Agent",
    page_icon="📋",
    layout="wide"
)

st.title("📋 AI PRD Reviewer & Rating Agent")
st.caption("Automated rubric grading, gap detection, and copy-pasteable requirement improvements.")

with st.sidebar:
    st.header("⚙️ Configuration")
    provider = st.radio(
        "AI Provider",
        options=["Claude (Anthropic API)", "Gemini (Google AI Studio)"],
        index=1
    )

    # The saved key is never put into the text box: a widget's value is sent to
    # the visitor's browser, so a pre-filled key would be readable by anyone.
    if provider.startswith("Claude"):
        typed_key = st.text_input(
            "Anthropic API Key",
            type="password",
            help="Leave empty to use the key saved in secrets. Requires a Claude Console API key (platform.claude.com), billed separately from Claude Pro."
        )
        api_key = typed_key or get_secret("ANTHROPIC_API_KEY")
        model_choice = st.selectbox("Claude Model", options=CLAUDE_MODELS, index=0)
    else:
        typed_key = st.text_input(
            "Gemini API Key",
            type="password",
            help="Leave empty to use the key saved in secrets. Free key from Google AI Studio (aistudio.google.com)."
        )
        api_key = typed_key or get_secret("GEMINI_API_KEY")
        model_choice = st.selectbox("Gemini Model", options=GEMINI_MODELS, index=0)

    st.divider()
    st.markdown("### 📊 Scoring Rubric")
    st.markdown("""
    - **1/5:** Missing / Vague
    - **2/5:** Mentioned, lacks detail
    - **3/5:** Happy path only
    - **4/5:** Clear, minor gaps
    - **5/5:** Engineering-ready
    """)

col_input, col_sample = st.columns([3, 1])
with col_sample:
    st.write("")
    st.write("")
    if st.button("Load Sample PRD", use_container_width=True):
        st.session_state["prd_input"] = SAMPLE_PRD

uploaded_file = st.file_uploader(
    "Upload PRD Document (.pdf, .docx, .md, .txt)",
    type=["pdf", "docx", "md", "txt"]
)

if uploaded_file is not None:
    try:
        filename = uploaded_file.name.lower()
        if filename.endswith(".pdf"):
            reader = PdfReader(uploaded_file)
            extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
            st.session_state["prd_input"] = extracted
        elif filename.endswith(".docx"):
            doc = docx.Document(uploaded_file)
            extracted = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
            st.session_state["prd_input"] = extracted
        else:
            st.session_state["prd_input"] = uploaded_file.read().decode("utf-8")
        st.success(f"Loaded `{uploaded_file.name}` ({len(st.session_state['prd_input'])} characters)")
    except Exception as e:
        st.error(f"Error reading file: {e}")

prd_text = st.text_area(
    "PRD Content (Paste or edit below):",
    value=st.session_state.get("prd_input", ""),
    height=260,
    placeholder="Paste your Product Requirements Document here..."
)

if st.button("🚀 Analyze & Rate PRD", type="primary", use_container_width=True):
    if not api_key:
        st.error(f"Please enter your API Key for {provider} in the left sidebar.")
    elif not prd_text.strip():
        st.warning("Please upload a PRD file, paste text, or click 'Load Sample PRD'.")
    else:
        with st.spinner("Evaluating PRD against engineering & product rubric..."):
            try:
                if provider.startswith("Claude"):
                    review, used_model = run_with_claude(api_key, model_choice, prd_text)
                else:
                    review, used_model = run_with_gemini(api_key, model_choice, prd_text)
                st.session_state["last_review"] = review
                st.session_state["used_model"] = used_model
            except Exception as e:
                st.error(f"Agent execution failed: {e}")

# ==========================================
# 4. RESULTS DASHBOARD & EXPORT
# ==========================================
if "last_review" in st.session_state:
    review: PRDReview = st.session_state["last_review"]
    st.divider()
    st.subheader(f"Evaluation Report: {review.product_title}")
    if "used_model" in st.session_state:
        st.caption(f"Evaluated using `{st.session_state['used_model']}`")

    m1, m2, m3 = st.columns(3)
    m1.metric("Overall Rating", f"{review.overall_score:.1f} / 5.0")
    m2.metric("Readiness Status", review.readiness_status)
    m3.metric("Missing Sections", f"{len(review.missing_sections)} detected")

    st.info(f"**Executive Summary:** {review.executive_summary}")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### ✅ Top Strengths")
        for s in review.top_strengths:
            st.markdown(f"- {s}")
    with c2:
        st.markdown("#### 🚨 Critical Blockers")
        for b in review.critical_blockers:
            st.markdown(f"- {b}")

    if review.missing_sections:
        st.warning("**Missing Standard Sections:** " + ", ".join(review.missing_sections))

    st.markdown("### 🔍 Criterion-by-Criterion Breakdown & Fixes")
    for item in review.criteria_breakdown:
        badge = "🟢" if item.score >= 4 else ("🟡" if item.score == 3 else "🔴")
        with st.expander(f"{badge} {item.criterion} — Score: {item.score}/5", expanded=True):
            st.markdown(f"**Evidence in PRD:** _{item.evidence_quote}_")
            st.markdown(f"**Gap Analysis:** {item.gap_analysis}")
            st.markdown("**Suggested Addition / Rewrite (Copy-Paste Ready):**")
            st.code(item.actionable_rewrite, language="markdown")

    md_lines = [
        f"# PRD Review Report: {review.product_title}",
        f"- **Overall Score:** {review.overall_score:.1f} / 5.0",
        f"- **Status:** {review.readiness_status}",
        "",
        "## Executive Summary",
        review.executive_summary,
        "",
        "## Critical Blockers",
    ]
    md_lines.extend(f"- {b}" for b in review.critical_blockers)
    md_lines.append("")
    md_lines.append("## Detailed Rubric Breakdown")

    for item in review.criteria_breakdown:
        md_lines.extend([
            "",
            f"### {item.criterion} ({item.score}/5)",
            f"- **Evidence:** {item.evidence_quote}",
            f"- **Gap:** {item.gap_analysis}",
            "- **Suggested Fix:**",
            "```markdown",
            item.actionable_rewrite,
            "```"
        ])

    md_report = "\n".join(md_lines)

    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            label="📥 Download Review Report (.md)",
            data=md_report,
            file_name="prd_review_report.md",
            mime="text/markdown",
            use_container_width=True
        )
    with dl2:
        st.download_button(
            label="📥 Download Raw JSON Output (.json)",
            data=review.model_dump_json(indent=2),
            file_name="prd_review.json",
            mime="application/json",
            use_container_width=True
        )
````

### 4.4 README.md

A short description that GitHub shows on the project page.

```markdown
# AI PRD Reviewer & Rating Agent

An automated Product Requirements Document (PRD) evaluator built with Streamlit, Anthropic Claude, and Google Gemini.

## Features
- Dual AI provider support: Claude or Gemini, with automatic retry and fallback for Gemini.
- Multi-format input: upload .pdf, .docx, .md or .txt, paste text, or load the built-in sample.
- Structured rubric grading: scores 1-5 across 5 product and engineering criteria using strict Pydantic schemas.
- Copy-pasteable rewrites for weak sections.
- Exportable reports as Markdown or JSON.

## Local setup (Windows PowerShell)
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py

## API keys
Put keys in .streamlit/secrets.toml (git-ignored) or in Streamlit Cloud secrets:
GEMINI_API_KEY = "your-key"
```

**Check:** the VS Code sidebar shows `.streamlit`, `venv`, `.gitignore`, `app.py`, `README.md` and `requirements.txt`, all at the same level. No file name ends in `.txt.txt` or `.py.txt`.

## Part 5: How the code works

`app.py` is one script that Streamlit runs from top to bottom every time you click or type anything on the page. Each run redraws the page, and `st.session_state` carries values from one run to the next. The script has four numbered sections, marked by `# ====` comment lines.

```mermaid
flowchart LR
    A["1. PRD comes in<br/>upload, paste or sample"] --> B["2. Text is extracted<br/>pypdf, python-docx or UTF-8"]
    B --> C["3. Analyze is clicked<br/>key and text are checked"]
    C --> D["4. Gemini is called<br/>rubric + PRD + answer form"]
    D -- "busy (503 or 429): wait 1.5 s, retry, then the next model" --> D
    D --> E["5. Answer is checked<br/>Pydantic validates the JSON"]
    E --> F["6. Report is shown<br/>scores, fixes, .md and .json"]
```

Only step 4 leaves your computer: it is the single call to Google, and it retries while Gemini is busy. Any other error stops the run and appears in red on the page.

### Section 1: the answer form (schemas)

`CriterionScore` and `PRDReview` are Pydantic classes. Think of them as a form the AI must fill in, field by field.

- `PRDReview` holds the whole review: title, overall score, readiness status, summary, strengths, blockers, the five criterion scores, and missing sections.
- `CriterionScore` holds one criterion: its name, a score from 1 to 5, a quote from the PRD as evidence, what is missing, and a ready-to-paste rewrite.
- Each `Field(description=...)` is sent to the AI as an instruction for that field.

The form is passed to Gemini as `response_schema`, so Gemini must reply with JSON in exactly this shape. `PRDReview.model_validate_json(...)` then checks the reply. A reply with a missing or wrongly typed field raises an error instead of producing a half-broken page.

### Section 2: the rubric (system prompt)

`SYSTEM_PROMPT` is the instruction the AI reads before every review. It sets the AI's role, lists the five criteria with the questions to ask for each, defines what each score from 1 to 5 means, and adds three rules: no generic advice, cite evidence, and compute the overall score as the average.

To change what the agent checks, edit this text. Keep the schema descriptions in step: if you add a sixth criterion, change "all 5 core rubric criteria" in `PRDReview` too.

`SAMPLE_PRD` is a deliberately weak PRD that the **Load Sample PRD** button puts into the text box, so you can test without a file.

### Section 2, continued: settings and the AI calls

- `GEMINI_MODELS` lists the Gemini models. The first is the default, and the order is the fallback order.
- `get_secret` looks for a key in `.streamlit/secrets.toml`, then in the PC's environment variables, and returns an empty value if neither has it.
- `run_with_gemini` sends the PRD to Gemini and returns the review plus the name of the model that answered:
  1. It tries the model you picked, then each other model in the list.
  2. Each model gets up to 2 attempts.
  3. On a "busy" error (`503`, `UNAVAILABLE`) or a "too many requests" error (`429`), it waits 1.5 seconds and tries again.
  4. Any other error, such as a wrong key or an unknown model name, stops at once and shows the message.
  5. If every attempt fails, it reports that all Gemini models are busy.
- `run_with_claude` does the same job through Anthropic's Claude. It needs a paid Claude API key and is optional.

The Gemini call sets no `temperature` (how random the answer is). Some Gemini models reject a custom temperature, so the code leaves the model's default.

### Section 3: the page

- `st.set_page_config` sets the browser tab title and wide layout. It must be the first Streamlit command in the script.
- The **sidebar** has the provider choice, the API key box, the model choice, and a reminder of what each score means. **The provider starts on Gemini. The key box starts empty: a key you type there is used; otherwise the app uses the saved key, which never appears on the page.**
- The **main area** has the sample button, the file uploader, a text box with the PRD, and the **Analyze & Rate PRD** button.
- Uploaded files become plain text: PDFs through `pypdf`, page by page; Word files through `python-docx`, paragraph by paragraph; `.md` and `.txt` files are read directly.
- When you click Analyze, the code checks there is a key and some text, shows a spinner, calls the AI, and stores the result in `st.session_state["last_review"]`.

### Section 4: the results and downloads

If a review is stored, the page shows:

- three headline numbers: overall rating, readiness status, and how many standard sections are missing;
- the executive summary, strengths and critical blockers;
- one expandable panel per criterion, marked green for 4 or 5, yellow for 3, and red for 1 or 2;
- two download buttons: a Markdown report built line by line, and the raw JSON from `model_dump_json`.

The review stays on screen until you run a new one, even if you change the text in the box.

## Part 6: Install the libraries, run the app, and test it

All commands in this part run in PowerShell, inside the project folder, with `(venv)` showing at the start of the prompt.

### 6.1 Install the libraries

First update pip, the installer itself. Newer pip versions find ready-made packages more reliably:

```powershell
python -m pip install --upgrade pip
```

Then install everything listed in `requirements.txt`. This takes 1 to 3 minutes and ends with a line starting `Successfully installed`:

```powershell
python -m pip install -r requirements.txt
```

**Check:**

```powershell
python -c "import streamlit, google.genai, anthropic, pydantic, pypdf, docx; print('all good')"
```

You should see `all good`. A `ModuleNotFoundError` names the missing library: run the install command again and read its last lines for the reason.

### 6.2 Start the app

```powershell
python -m streamlit run app.py
```

- The first time only, Streamlit may ask for an email address. Just press **Enter** to skip it.
- Your browser opens at `http://localhost:8501`. If it does not, open that address yourself.
- The app runs only while this PowerShell window stays open. To stop it, click in the window and press **Ctrl+C**.
- After you edit and save `app.py`, click **Rerun** at the top right of the page to see the change.

### 6.3 First test: the built-in sample

1. In the sidebar, check that **Gemini (Google AI Studio)** is selected under **AI Provider**. It is the default.
2. Leave the **Gemini API Key** box empty: the app uses the key from `secrets.toml` without showing it. Paste a key there only if you skipped the secrets file.
3. Leave the model as `gemini-3.5-flash-lite`.
4. Click **Load Sample PRD**. The text box fills with the "Smart Notification Digest" PRD.
5. Click **Analyze & Rate PRD** and wait 10 to 60 seconds.

A report appears under the button. The sample is deliberately thin, so it should score low and show "Major Revision Required".

### 6.4 Full test with the two sample PRDs

The Appendix holds a weak PRD and a strong PRD. Save each into a new file in VS Code, for example `sample_bad_prd.md` and `sample_good_prd.md`, then upload them with the app's file uploader. To test PDF and Word reading too, open a sample in Microsoft Word and use **File > Save As** to save a `.docx` and a `.pdf` copy.

Before you click **Load Sample PRD** again, remove any uploaded file with the **X** next to its name. An uploaded file replaces the text box contents on every click.

| Test | What to do | Expected result |
| --- | --- | --- |
| Weak PRD | Upload `sample_bad_prd` (any format) and analyse | About 1.5 to 2.0 out of 5, "Major Revision Required", several missing sections |
| Strong PRD | Upload `sample_good_prd` and analyse | About 4.6 to 5.0 out of 5, "Ready for Engineering" or "Needs Minor Edits" |
| Markdown download | Click **Download Review Report (.md)** | A file with the score, summary, blockers and five criterion sections |
| JSON download | Click **Download Raw JSON Output (.json)** | A file whose `criteria_breakdown` holds five entries |
| No key | Clear the key box, click Analyze | Red message asking for the API key |
| No text | Clear the text box and any upload, click Analyze | Yellow message asking for a PRD |

Scores can differ by about half a point between runs of the same PRD, because AI answers vary slightly. The weak PRD should always score far below the strong one.

**Check:** the weak and strong samples land in their expected ranges, and both downloads open in VS Code.

## Part 7: Put the project on GitHub

GitHub stores your code online. Streamlit's free hosting (Part 8) reads the code from there. The one thing that must never reach GitHub is `secrets.toml`, and the `.gitignore` file from Part 4 ensures that.

### 7.1 Create a GitHub account

Sign up at [github.com](https://github.com/). The free plan is enough.

Then keep your email private: open **Settings > Emails**, tick **Keep my email addresses private**, and copy the address shown that ends in `@users.noreply.github.com`. Every upload is stamped with an email, and on a public project anyone can read it.

### 7.2 Tell Git who you are

Run once per PC, with your own name and the noreply address from 7.1:

```powershell
git config --global user.name "<Your Name>"
```

```powershell
git config --global user.email "<id+username@users.noreply.github.com>"
```

### 7.3 Create an empty repository on GitHub

1. On GitHub, click **+** at the top right, then **New repository**.
2. Name it `prd-reviewer-agent`. Choose **Public** or **Private**; both work with Streamlit's free hosting.
3. **Leave "Add a README file", ".gitignore" and "license" unticked.** The project already has these, and a second README on GitHub makes the first upload fail.
4. Click **Create repository** and copy the address it shows, such as `https://github.com/<username>/prd-reviewer-agent.git`.

### 7.4 Make the first upload

Run these one at a time in the project folder:

```powershell
git init
```

```powershell
git branch -M main
```

```powershell
git add .
```

```powershell
git status
```

**Stop and read the `git status` output.** Under "Changes to be committed" it must list exactly four files: `.gitignore`, `README.md`, `app.py` and `requirements.txt`. If `venv/` or `.streamlit/` appears, do not continue: run `git reset`, check that `.gitignore` is named correctly, sits in the main folder and is saved as UTF-8, then run `git add .` and `git status` again.

When the list is right:

```powershell
git commit -m "First version of the PRD reviewer agent"
```

```powershell
git remote add origin <the-address-you-copied>
```

```powershell
git push -u origin main
```

The first push opens a browser window asking you to sign in to GitHub. Sign in and click **Authorize**. Later pushes do not ask again.

**Check:** refresh the repository page on GitHub. It shows the four files and no `.streamlit` or `venv` folder.

### 7.5 Upload later changes

After you change files, upload the new version with three commands:

```powershell
git add .
```

```powershell
git commit -m "<short description of the change>"
```

```powershell
git push
```

If your key ever reaches GitHub, even for a minute, treat it as stolen: delete it in Google AI Studio and create a new one. Deleting the file from GitHub is not enough, because Git keeps every old version.

## Part 8: Publish the app on Streamlit Community Cloud

Streamlit Community Cloud runs your app for free at a public address such as `https://<name>.streamlit.app`. It installs `requirements.txt` and runs `app.py` straight from your GitHub repository.

Read the Security checklist before you deploy: a public app with your key in its secrets lets any visitor use your free Gemini allowance.

### 8.1 Create the app

1. Go to [share.streamlit.io](https://share.streamlit.io/) and click **Continue with GitHub**. Allow Streamlit to access your GitHub account when asked.
2. Click **Create app**, then choose to deploy an app from GitHub.
3. Fill in:
   - **Repository:** `<username>/prd-reviewer-agent`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **App URL:** pick a short name; it becomes `https://<name>.streamlit.app`.
4. Open **Advanced settings**:
   - **Python version:** choose the same version you use locally, such as 3.12. It cannot be changed later without deleting and re-creating the app.
   - **Secrets:** paste the same line as in your local `secrets.toml`: `GEMINI_API_KEY = "<your-key>"`.
5. Click **Save**, then **Deploy**.

A log shows the libraries being installed. The first build takes 2 to 5 minutes, then the app opens.

**Check:** repeat test 6.3 on the public address. Analyze works without typing a key when the cloud secret was read.

### 8.2 Keep it up to date

- **Code changes:** push to GitHub (Part 7.5). The app picks up the new code by itself within a minute or two.
- **Changes to `requirements.txt`, or an app that looks stale:** click **Manage app** at the bottom right of the app, then the three-dot menu, then **Reboot app**.
- **Change or add a key:** open the app's **Settings** from the three-dot menu at [share.streamlit.io](https://share.streamlit.io/), then **Secrets**. Edit, save, and the app restarts.

### 8.3 When something goes wrong in the cloud

- **Read the logs.** Click **Manage app** at the bottom right of the app. The panel shows the same messages PowerShell shows locally, including the full error.
- **"ModuleNotFoundError" in the logs:** `requirements.txt` is missing a library, misspelled, or not in the main folder of the repository.
- **"This app has gone to sleep":** free apps sleep after a period without visitors. Click the button to wake it; it takes about a minute.
- **Limit who can open it:** in the app's **Settings > Sharing**, you can make the app viewable only by people you invite by email.

## Troubleshooting

Find the words of your error in the left column. Entries marked **(seen while building)** actually happened while this agent was built.

### Installing Python and libraries

| Error or symptom | Cause | Fix |
| --- | --- | --- |
| `'python' is not recognized`, or typing `python` opens the Microsoft Store | Python is not on PATH, and Windows offers its Store shortcut instead | Use `py -3.12` as this guide does. To silence the Store shortcut, open **Settings > Apps > Advanced app settings > App execution aliases** and turn off `python.exe` and `python3.exe` |
| `'py' is not recognized` | The Python launcher is not installed | Reinstall Python from python.org (Part 1.2), then open a new PowerShell window |
| `Fatal error in launcher: Unable to create process using "...python.exe"` after typing `pip` **(seen while building)** | The plain `pip` command belongs to another or deleted Python on the PC | Activate the venv and always type `python -m pip` |
| Libraries are installed but the app says `ModuleNotFoundError` | They went into a different Python, or the app was started with plain `streamlit` | Activate the venv, run the Part 2 check, then use `python -m pip` and `python -m streamlit` |
| `ModuleNotFoundError: No module named 'anthropic'` **(seen while building)** | `requirements.txt` gained a library that was never installed | `python -m pip install -r requirements.txt` |
| `running scripts is disabled on this system` | Windows blocks the venv activation script | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, answer `Y` |
| `Microsoft Visual C++ 14.0 or greater is required`, `metadata-generation-failed`, or anything about Rust or cargo during install | Your Python is newer than the ready-made packages for a library | Recreate the venv with Python 3.12: close the app, run `Remove-Item -Recurse -Force venv`, then repeat Part 2.2, 2.3 and 6.1 |

### Starting and running the app

| Error or symptom | Cause | Fix |
| --- | --- | --- |
| `Error parsing secrets file ... Invalid statement (at line 1, column 1)` in PowerShell, and Analyze asks for a key **(seen while building)** | `secrets.toml` starts with an invisible BOM marker, usually because PowerShell created it | Open it in VS Code, click **UTF-8 with BOM** at the bottom right, choose **Save with Encoding > UTF-8** |
| "Please enter your API Key for Gemini" although `secrets.toml` holds the key, and no parsing error | `secrets.toml` is in the wrong folder or the setting name is misspelled, or the app was started from another folder | The file must be `.streamlit\secrets.toml` inside the folder where you run `python -m streamlit run app.py`; the setting must be `GEMINI_API_KEY` |
| "Please enter your API Key for Claude" | The provider was switched to Claude | Select **Gemini (Google AI Studio)** in the sidebar |
| `IndentationError` or `SyntaxError` when the app starts | Part of `app.py` was lost or retyped while pasting | Select all in `app.py`, delete, and paste the whole code from Part 4.3 again |
| `Port 8501 is already in use`, or the page shows an old version | Another copy of the app is still running | Press Ctrl+C in the other PowerShell window, or start on another port: `python -m streamlit run app.py --server.port 8502` |
| The browser does not open | Normal on some PCs | Open `http://localhost:8501` yourself |

### Gemini errors (shown in red after clicking Analyze)

| Error or symptom | Cause | Fix |
| --- | --- | --- |
| `400 INVALID_ARGUMENT ... API key not valid` **(seen while building)** | The key is wrong, has extra spaces, or is still the placeholder text | Copy the key again from AI Studio into `secrets.toml` or the sidebar |
| `404 NOT_FOUND ... is not found` for a model **(seen while building)** | Google retired or renamed that model; older names such as `gemini-2.5-flash` stopped working for new keys | List the models your key can use (below) and update `GEMINI_MODELS` in `app.py` |
| `503 UNAVAILABLE`, or "All Gemini models are temporarily busy" **(seen while building)** | Google's servers are overloaded | Wait a few minutes and click Analyze again; the app already retries and switches models |
| `429 RESOURCE_EXHAUSTED` | You reached the free-tier limit | Wait a minute for the per-minute limit, or until the next day for the daily limit |
| An error about `temperature` **(seen while building)** | Some models only accept their default temperature | Do not add a `temperature` setting to the Gemini call |
| `ValidationError` or "Invalid JSON" | The AI's answer was cut off or did not match the form | Click Analyze again; for a very long PRD, shorten it or review it in parts |

### Reading files

| Error or symptom | Cause | Fix |
| --- | --- | --- |
| A PDF loads with 0 characters, or as nonsense | The PDF is a scan: pictures of text, not text | Export a text-based PDF from the original document, or paste the text instead |
| `'utf-8' codec can't decode` for a `.txt` or `.md` file | The file was saved in an older encoding | Open it in VS Code and save it with **Save with Encoding > UTF-8** |
| A `.doc` file cannot be selected | Only the newer Word format is supported | Open it in Word and save it as `.docx` |
| Tables in a Word file are missing from the text box | The app reads paragraphs only, not tables | Copy the table contents into the text box by hand |

### Git and GitHub

| Error or symptom | Cause | Fix |
| --- | --- | --- |
| `Author identity unknown` | Git does not know your name and email yet | Run the two commands in Part 7.2 |
| `! [rejected] main -> main (fetch first)` | The GitHub repository was created with its own README | `git pull origin main --allow-unrelated-histories --no-edit`, then `git push` |
| `remote origin already exists` | `git remote add` was run twice | `git remote set-url origin <the-address-you-copied>` |
| `src refspec main does not match any` | Nothing has been committed yet | Run `git add .` and `git commit -m "..."` first |
| `fatal: not a git repository` | PowerShell is in a different folder | `cd $HOME\prd-reviewer-agent` |

### List the models your key can use

Google changes its model names over time. When you get a 404 for a model, create a file named `check_models.py` in the project folder with this code:

```python
import tomllib
from google import genai

with open(".streamlit/secrets.toml", "rb") as f:
    key = tomllib.load(f)["GEMINI_API_KEY"]

client = genai.Client(api_key=key)
for model in client.models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name)
```

Run it with `python check_models.py`. Each line is a model you can use, such as `models/gemini-3.5-flash-lite`. Put the names without `models/` into `GEMINI_MODELS` in `app.py`, best first.

### Pin the tested versions

If a future library update breaks the app, replace `requirements.txt` with the exact versions this guide was tested with, then run `python -m pip install -r requirements.txt` again:

```text
streamlit==1.68.0
google-genai==3.7.0
anthropic==2.17.0
pydantic==2.14.4
pypdf==7.2.0
python-docx==1.2.0
```

## Security checklist

Your API key is the only secret in this project. Each item below closes one way it can leak.

- [ ] `.gitignore` exists and lists `.streamlit/secrets.toml` **before** your first `git add`.
- [ ] `git status` showed exactly four files before your first commit.
- [ ] The key appears only in `secrets.toml` and in Streamlit Cloud's Secrets box: never in `app.py`, the README, a chat message, a screenshot or a screen recording.
- [ ] Your commits use your `@users.noreply.github.com` address, not your personal email.
- [ ] You test with sample or public PRDs only, because the free tier may use what you send.
- [ ] Before sharing the public app, you decided who may use your free allowance (see the end of this section).
- [ ] Any key that was ever exposed has been deleted in AI Studio and replaced.

### Leaks that are easy to miss

**Screenshots.** A key visible in a screenshot is leaked, even if the image is shared only once. **(Seen while building:** a key appeared in a screenshot and had to be replaced.**)** To replace a key, open [aistudio.google.com](https://aistudio.google.com/), go to **Get API key**, delete the old key, and create a new one. Then update `secrets.toml` and the Streamlit Cloud Secrets box.

**Git history.** Deleting a leaked key from GitHub does not remove it: Git keeps every old version, and bots scan public repositories for keys within minutes. Always replace the key.

**The key box.** Never pre-fill the sidebar key box with the saved key, for example with `value=get_secret("GEMINI_API_KEY")`. Streamlit sends every widget's value to the visitor's browser, and `type="password"` only hides it behind dots: anyone could read the real key with the browser's developer tools. That is why the code in Part 4.3 leaves the box empty and picks the key on the server instead:

```python
api_key = typed_key or get_secret("GEMINI_API_KEY")
```

A key typed into the box is used if there is one; otherwise the saved key is used, and it never leaves the server.

Even so, every visitor's review uses your free allowance. To prevent that, either leave the cloud Secrets box empty so each visitor must paste their own key, or limit who can open the app in **Settings > Sharing** (Part 8.3).

## Known limitations and optional improvements

The agent works as built, but these limits are worth knowing, and each has a small improvement you can make.

| Limitation | What you notice | Possible improvement |
| --- | --- | --- |
| The AI computes the overall score itself | The overall score can differ slightly from the true average of the five scores | After the AI call, set `review.overall_score = round(sum(c.score for c in review.criteria_breakdown) / len(review.criteria_breakdown), 1)` |
| Scores are not limited to 1 to 5 in the schema | Very rarely, an out-of-range score | Add limits in `CriterionScore`: `score: int = Field(ge=1, le=5, description=...)` |
| AI answers vary | The same PRD can score about half a point differently between runs | Run important reviews twice and compare |
| Word tables, headers and footers are not read | Content inside tables is missing from the review | Extend the `.docx` branch to also read `doc.tables` |
| Scanned PDFs have no text | The text box stays empty | Paste the text, or add an OCR step |
| No length limit | Very long PRDs can fail or use up the free allowance quickly | Review long PRDs one section at a time |
| A loaded file replaces the text box on every click | Load Sample PRD seems to do nothing while a file is uploaded | Remove the file with its X first |
| Future Streamlit versions may drop `use_container_width` | A warning or error naming that setting | Replace `use_container_width=True` with `width="stretch"` |
| Model names age | Errors with code 404 after Google retires a model | Use `check_models.py` (Troubleshooting) and update `GEMINI_MODELS` |

## Appendix: sample PRDs for testing

Use these two PRDs for the tests in Part 6.4. Copy each into its own file in VS Code and save it as `.md`.

### Sample A: weak PRD (expected about 1.5 to 2.0 out of 5)

Save as `sample_bad_prd.md`. It is deliberately vague: no metrics, no edge cases, no non-functional requirements.

```markdown
# PRD: AI Study Assistant
Author: Product Team | Status: Draft

## 1. Overview & Problem
Students have a hard time studying for exams because they have too many notes and PDFs. We want to build an AI chatbot inside our app so students can study faster and get better grades.

## 2. Goals
- Make studying easier for students.
- Increase user engagement and retention.
- Use AI to answer questions from notes.

## 3. Features & Requirements
- Users should be able to upload their study notes.
- Add a chat screen where the user types a question and the AI answers it.
- Add a button to generate flashcards or a quick quiz from the notes.
- Save the chat history so the user can view it later.

## 4. Timeline
We want to launch this before final exams next month.
```

### Sample B: strong PRD (expected about 4.6 to 5.0 out of 5)

Save as `sample_good_prd.md`. It has baseline data, measurable goals, scope limits, Given/When/Then criteria, edge cases and non-functional requirements.

```markdown
# PRD: Smart Expense Split & Group Settlement (v1.2)
Owner: Core Payments PM | Tech Lead: S. Ahmed | Target Release: Q4 2026

## 1. Problem Statement & Business Context
Peer-to-peer (P2P) transfer data from Q2–Q3 2026 shows 38% of multi-recipient transfers occur within 2 hours of a restaurant or ride-share POS transaction, yet users manually calculate splits outside the app. Post-transaction surveys (n=1,240) indicate 61% of users abandon splitting small bills (< PKR 3,000) due to friction in requesting money individually.

## 2. Success Metrics (KPIs)
- Primary: Achieve 22% adoption among active P2P senders within 60 days of launch.
- Secondary: Increase monthly P2P transaction frequency per active user by 15%.
- Guardrail: Keep split-request creation flow completion time under 25 seconds (p90) with < 0.5% payment failure rate.

## 3. Target Personas & Scope Boundaries
- Primary Persona: University students and young professionals (ages 18–30) splitting dining, fuel, and group trip expenses.
- In Scope (v1): Equal split, exact-amount custom split, percentage split, automated payment reminders (once after 24h), and Raast/in-app wallet settlement.
- Out of Scope (Non-Goals): OCR receipt line-item scanning, recurring monthly subscriptions, and multi-currency FX conversion (deferred to v2).

## 4. Functional Requirements & Acceptance Criteria
- FR-1: Split Creation from Transaction History — Given a settled POS or P2P debit transaction of at least PKR 100, when the user taps 'Split Bill', then they can select 1 to 15 contacts from their phonebook or recent transfers.
- FR-2: Split Calculation & Validation — Given a custom or percentage split, when the sum of participant shares does not equal 100% of the total bill (within PKR 1 rounding tolerance), then the 'Send Requests' CTA remains disabled and displays the exact remaining balance.
- FR-3: One-Tap Settlement — Given a recipient receives a split request push notification, when they tap 'Pay Now' and authenticate via biometric/PIN, then funds transfer immediately to the creator's wallet and the split item status updates to 'Settled' in real time.

## 5. Edge Cases & Error Handling
- Non-Registered Contacts: If an invited phone number has no account, generate a deep-link SMS invite; hold the pending split slot for 7 days before auto-expiring.
- Insufficient Balance / Raast Timeout: If settlement fails due to insufficient funds or downstream bank timeout (> 10s), retain the request in 'Pending' state, prevent duplicate debits via idempotency keys, and display a retry prompt.
- Self-Share & Rounding: Creator's own share is automatically marked 'Paid'; any 1-rupee remainder from odd splits is assigned to the bill creator.

## 6. Non-Functional Requirements (NFRs)
- Performance: Split group creation API p95 latency < 300 ms; push notification dispatch < 3 seconds.
- Security & Privacy: Mask full IBAN/account numbers in group views; enforce idempotency keys on all settlement endpoints; rate-limit split reminders to 1 per 24 hours per debtor to prevent spam.
- Analytics & Telemetry: Log events `split_initiated`, `split_mode_selected`, `split_request_sent`, and `split_settled` with `group_size` and `total_amount_bucket` properties.
```
