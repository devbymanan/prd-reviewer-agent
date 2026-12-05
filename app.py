import os
import streamlit as st
from google import genai
from google.genai import types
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
    default_key = ""
    try:
        default_key = st.secrets.get("GEMINI_API_KEY", os.environ.get("GEMINI_API_KEY", ""))
    except Exception:
        default_key = os.environ.get("GEMINI_API_KEY", "")

    api_key = st.text_input(
        "Gemini API Key",
        value=default_key,
        type="password",
        help="Get a free key from Google AI Studio (aistudio.google.com)"
    )
    model_choice = st.selectbox(
        "Model",
        options=["gemini-2.5-flash", "gemini-2.5-pro"],
        index=0,
        help="Flash is fast and free-tier friendly; Pro gives deeper architectural critique."
    )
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
        st.error("Please enter your Gemini API Key in the left sidebar.")
    elif not prd_text.strip():
        st.warning("Please upload a PRD file, paste text, or click 'Load Sample PRD'.")
    else:
        with st.spinner("Evaluating PRD against engineering & product rubric..."):
            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=model_choice,
                    contents=f"Please review and rate the following PRD:\n\n{prd_text}",
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        response_mime_type="application/json",
                        response_schema=PRDReview,
                        temperature=0.2,
                    ),
                )
                review = PRDReview.model_validate_json(response.text)
                st.session_state["last_review"] = review
            except Exception as e:
                st.error(f"Agent execution failed: {e}")

# ==========================================
# 4. RESULTS DASHBOARD & EXPORT
# ==========================================
if "last_review" in st.session_state:
    review: PRDReview = st.session_state["last_review"]
    st.divider()
    st.subheader(f"Evaluation Report: {review.product_title}")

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
