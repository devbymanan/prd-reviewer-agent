"""Web page for the PRD Assessment Agent. Run with:  python -m streamlit run app.py"""

import os
from pathlib import Path

import streamlit as st

import agent

SAMPLES = Path(__file__).parent / "samples"
VERDICT_STYLE = {
    agent.VERDICTS[0]: st.success,
    agent.VERDICTS[1]: st.warning,
    agent.VERDICTS[2]: st.error,
}


def get_secret(key_name: str) -> str:
    try:
        return st.secrets.get(key_name, os.environ.get(key_name, ""))
    except Exception:
        return os.environ.get(key_name, "")


def load_sample(file_name: str) -> None:
    st.session_state["prd_input"] = (SAMPLES / file_name).read_text(encoding="utf-8")


# ==========================================
# PAGE SETUP AND SIDEBAR
# ==========================================
st.set_page_config(page_title="PRD Assessment Agent", page_icon="📋", layout="wide")
st.title("📋 PRD Assessment Agent")
st.caption("Validates (are we building the right thing?) and verifies (is the document built right?) "
           "a Product Requirements Document.")

with st.sidebar:
    st.header("⚙️ Settings")
    # The saved key is never put into the text box: a widget's value is sent to
    # the visitor's browser, so a pre-filled key would be readable by anyone.
    typed_key = st.text_input("Gemini API Key", type="password",
                              help="Leave empty to use the key saved in secrets. "
                                   "Free key from Google AI Studio (aistudio.google.com).")
    api_key = typed_key or get_secret("GEMINI_API_KEY")
    model_choice = st.selectbox("Gemini Model", options=agent.GEMINI_MODELS, index=0)

    st.divider()
    st.markdown("### Verdict rules")
    st.markdown(
        "- **Ready for Engineering Handoff:** overall 4.0 or more, no missing core section, no P0 blocker\n"
        "- **Major Gaps / Re-scope Required:** overall below 2.5, or 3+ missing sections, or 3+ P0 blockers\n"
        "- **Needs Product Refinement:** everything in between")
    st.markdown("### Scores")
    st.markdown("- Sections: 0 (missing) to 5\n- Validation and verification dimensions: 1 to 5\n"
                "- Overall: average of the validation and verification averages")
    st.caption(f"Prompt version {agent.PROMPT_VERSION}")

# ==========================================
# INPUT
# ==========================================
col_flawed, col_strong = st.columns(2)
col_flawed.button("Load flawed sample PRD", width="stretch",
                  on_click=load_sample, args=("flawed_prd.md",))
col_strong.button("Load strong sample PRD", width="stretch",
                  on_click=load_sample, args=("strong_prd.md",))

uploaded = st.file_uploader("Upload a PRD (.pdf, .docx, .md, .txt)", type=["pdf", "docx", "md", "txt"])
if uploaded is not None:
    file_id = (uploaded.name, uploaded.size)
    if st.session_state.get("loaded_file") != file_id:   # read each new file once only
        st.session_state["loaded_file"] = file_id
        try:
            st.session_state["prd_input"] = agent.read_document(uploaded.name, uploaded.getvalue())
            st.success(f"Loaded `{uploaded.name}` ({len(st.session_state['prd_input']):,} characters)")
        except Exception as error:
            st.error(f"Could not read `{uploaded.name}`: {error}")

prd_text = st.text_area("PRD content (paste or edit):", key="prd_input", height=280,
                        placeholder="Paste your Product Requirements Document here...")

if st.button("🔍 Assess PRD", type="primary", width="stretch"):
    if not api_key:
        st.error("Add your Gemini API key in the sidebar, or save it in .streamlit/secrets.toml.")
    else:
        try:
            with st.spinner("Validating and verifying the PRD... this takes 20 to 90 seconds."):
                st.session_state["report"] = agent.assess_prd(prd_text, api_key, model_choice)
        except ValueError as error:          # problems with the input itself
            st.warning(str(error))
        except Exception as error:           # problems reaching or using the AI
            st.error(f"The assessment failed: {error}")

# ==========================================
# REPORT
# ==========================================
report: agent.AssessmentReport | None = st.session_state.get("report")
if report is not None:
    a = report.assessment
    st.divider()
    st.subheader(f"Assessment: {a.product_title}")
    st.caption(f"Assessed with `{report.model_used}`, prompt version {report.prompt_version}")

    VERDICT_STYLE.get(report.verdict, st.info)(f"**Verdict: {report.verdict}**\n\n"
                                               + "\n".join(f"- {r}" for r in report.verdict_reasons))
    for warning in report.warnings:
        st.warning(warning)

    p0 = sum(1 for f in a.prioritized_findings if f.priority == "P0 Blocker")
    missing = sum(1 for s in a.section_checks if s.status == "Missing")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall score", f"{report.overall_score:.1f} / 5")
    m2.metric("Validation", f"{report.validation_score:.1f} / 5")
    m3.metric("Verification", f"{report.verification_score:.1f} / 5")
    m4.metric("P0 blockers / missing sections", f"{p0} / {missing}")

    st.info(f"**Executive summary:** {a.executive_summary}")

    tabs = st.tabs(["Prioritized findings", "Completeness", "Consistency",
                    "Ambiguity & scope", "Value alignment", "Scores"])

    with tabs[0]:
        badge = {"P0 Blocker": "🔴", "P1 High": "🟠", "P2 Medium": "🟡", "P3 Low": "⚪"}
        if not a.prioritized_findings:
            st.write("No findings.")
        for i, f in enumerate(a.prioritized_findings, 1):
            with st.container(border=True):
                st.markdown(f"**{i}. {badge[f.priority]} {f.priority} · {f.category}** · _{f.reference}_")
                st.markdown(f.issue)
                st.markdown(f"**Fix:** {f.recommended_fix}")

    with tabs[1]:
        st.markdown("#### Section-by-section scores")
        st.dataframe([{"Section": s.section, "Status": s.status, "Score (0-5)": s.score,
                       "Evidence": s.evidence, "Gap": s.gap} for s in a.section_checks],
                     hide_index=True, width="stretch")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Undefined edge cases")
            for e in a.undefined_edge_cases or ["None found"]:
                st.markdown(f"- {e}")
        with c2:
            st.markdown("#### Unaddressed user journeys")
            for j in a.unaddressed_user_journeys or ["None found"]:
                st.markdown(f"- {j}")

    with tabs[2]:
        if not a.consistency_issues:
            st.write("No contradictions found.")
        for c in a.consistency_issues:
            with st.container(border=True):
                st.markdown(f"**{c.conflict_type}** · _{', '.join(c.references)}_")
                st.markdown(c.description)
                st.markdown(f"**Fix:** {c.recommended_fix}")

    with tabs[3]:
        if not a.ambiguity_items:
            st.write("No vague or unquantified text found.")
        for item in a.ambiguity_items:
            with st.container(border=True):
                st.markdown(f"**{item.issue_type}** · _{item.reference}_")
                st.markdown(f"> {item.original_text}")
                st.markdown("**Rewrite (copy-paste ready):**")
                st.code(item.concrete_rewrite, language="text")

    with tabs[4]:
        # Cards instead of a table: tables cut long text off, and here every sentence matters.
        icon = {"Strong": "🟢", "Weak": "🟡", "None": "🔴"}
        if not a.feature_alignment:
            st.write("No features found.")
        for f in a.feature_alignment:
            with st.container(border=True):
                flags = " · ".join(f"`{x}`" for x in f.flags)
                st.markdown(f"**{icon[f.alignment]} {f.feature}** · _{f.reference}_ {flags}")
                st.markdown(f"**Pain point:** {f.user_pain_point}  \n"
                            f"**Business objective:** {f.business_objective}  \n"
                            f"**Alignment:** {f.alignment}  \n"
                            f"**Recommendation:** {f.recommendation}")

    with tabs[5]:
        st.dataframe([{"Type": "Validation", "Dimension": s.dimension, "Score (1-5)": s.score,
                       "Rationale": s.rationale} for s in a.validation_scores]
                     + [{"Type": "Verification", "Dimension": s.dimension, "Score (1-5)": s.score,
                         "Rationale": s.rationale} for s in a.verification_scores],
                     hide_index=True, width="stretch")

    d1, d2 = st.columns(2)
    d1.download_button("📥 Download report (.md)", data=agent.build_markdown_report(report),
                       file_name="prd_assessment_report.md", mime="text/markdown", width="stretch")
    d2.download_button("📥 Download raw data (.json)", data=report.model_dump_json(indent=2),
                       file_name="prd_assessment.json", mime="application/json", width="stretch")
