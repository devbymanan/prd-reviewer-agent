"""Test the agent against the sample PRDs and report what it caught and what it missed.

Usage (inside the activated venv):
    python evaluate.py                      # flawed and strong samples
    python evaluate.py --sample flawed      # one sample only
    python evaluate.py --model gemini-3.8-flash
    python evaluate.py --recheck test_results/<file>.json   # re-score a saved run, no AI call

Every run is saved in test_results/ so you can compare prompt versions in your testing log.
"""

import argparse
import json
import os
import tomllib
from datetime import datetime
from pathlib import Path

import agent

ROOT = Path(__file__).parent
SAMPLES = ROOT / "samples"
RESULTS = ROOT / "test_results"


def load_api_key() -> str:
    secrets = ROOT / ".streamlit" / "secrets.toml"
    if secrets.exists():
        with open(secrets, "rb") as f:
            key = tomllib.load(f).get("GEMINI_API_KEY", "")
        if key:
            return key
    return os.environ.get("GEMINI_API_KEY", "")


def _text_of(report: agent.AssessmentReport, parts: list[str]) -> str:
    data = report.assessment.model_dump()
    return " ".join(json.dumps(data[p]) for p in parts).lower()


def check_flaw(report: agent.AssessmentReport, flaw: dict) -> tuple[bool, str]:
    """Return (caught, evidence) for one planted flaw from the answer key."""
    a = report.assessment
    kind = flaw["check"]

    if kind == "flag":
        hits = [f.feature for f in a.feature_alignment
                if flaw["flag"] in f.flags
                and any(k.lower() in f.feature.lower() for k in flaw["feature_keywords"])]
        return len(hits) >= flaw["min_matches"], f"flagged {flaw['flag']!r}: {hits}"

    if kind == "mentions":
        text = _text_of(report, flaw["parts"])
        found = [k for k in flaw["keywords"] if k.lower() in text]
        return bool(found), f"keywords found: {found}"

    if kind == "ambiguity":
        quotes = " ".join(i.original_text.lower() for i in a.ambiguity_items
                          if i.issue_type in flaw["issue_types"])
        found = [k for k in flaw["text_keywords"] if k.lower() in quotes]
        return len(found) >= flaw["min_matches"], f"quoted: {found}"

    if kind == "section_status":
        status = next((s.status for s in a.section_checks if s.section == flaw["section"]), "absent")
        return status in flaw["status"], f"{flaw['section']} = {status}"

    if kind == "conflict":
        hits = [c for c in a.consistency_issues if c.conflict_type == flaw["conflict_type"]]
        return bool(hits), f"{len(hits)} '{flaw['conflict_type']}' conflict(s)"

    raise ValueError(f"Unknown check type: {kind}")


def evaluate_flawed(report: agent.AssessmentReport) -> dict:
    key = json.loads((SAMPLES / "flawed_prd_answer_key.json").read_text(encoding="utf-8"))
    rows = []
    for flaw in key["planted_flaws"]:
        caught, evidence = check_flaw(report, flaw)
        rows.append({"id": flaw["id"], "flaw": flaw["flaw"], "caught": caught, "evidence": evidence})
    verdict_ok = report.verdict == key["expected_verdict"]
    rows.append({"id": "verdict", "flaw": f"Verdict should be {key['expected_verdict']}",
                 "caught": verdict_ok, "evidence": report.verdict})
    caught = sum(r["caught"] for r in rows)
    return {"checks": rows, "caught": caught, "total": len(rows)}


def evaluate_strong(report: agent.AssessmentReport) -> dict:
    a = report.assessment
    missing = [s.section for s in a.section_checks if s.status == "Missing"]
    p0 = [f.reference for f in a.prioritized_findings if f.priority == "P0 Blocker"]
    rows = [
        {"id": "verdict", "flaw": "Verdict is not 'Major Gaps / Re-scope Required'",
         "caught": report.verdict != agent.VERDICTS[2], "evidence": report.verdict},
        {"id": "no-missing-sections", "flaw": "No core section reported missing (all nine exist)",
         "caught": not missing, "evidence": f"missing: {missing}"},
        {"id": "no-p0", "flaw": "No P0 blocker findings",
         "caught": not p0, "evidence": f"P0 references: {p0}"},
        {"id": "score", "flaw": "Overall score of 3.5 or more",
         "caught": report.overall_score >= 3.5, "evidence": f"overall {report.overall_score}"},
    ]
    caught = sum(r["caught"] for r in rows)
    return {"checks": rows, "caught": caught, "total": len(rows)}


EVALUATORS = {"flawed": ("flawed_prd.md", evaluate_flawed), "strong": ("strong_prd.md", evaluate_strong)}


def print_result(name: str, report: agent.AssessmentReport, result: dict) -> None:
    print(f"\n=== {name} sample | model {report.model_used} | prompt v{report.prompt_version} ===")
    print(f"Verdict: {report.verdict} | overall {report.overall_score} "
          f"(validation {report.validation_score}, verification {report.verification_score})")
    for row in result["checks"]:
        mark = "PASS" if row["caught"] else "MISS"
        print(f"  [{mark}] {row['id']}: {row['evidence']}")
    print(f"Score: {result['caught']}/{result['total']} checks passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sample", choices=["flawed", "strong", "all"], default="all")
    parser.add_argument("--model", default=agent.GEMINI_MODELS[0])
    parser.add_argument("--recheck", help="a saved test_results JSON file to re-score without calling the AI")
    args = parser.parse_args()

    if args.recheck:
        saved = json.loads(Path(args.recheck).read_text(encoding="utf-8"))
        saved["report"]["assessment"].setdefault("embedded_instructions", [])   # files saved before prompt v1.1
        report = agent.AssessmentReport.model_validate(saved["report"])
        _, evaluator = EVALUATORS[saved["sample"]]
        print_result(saved["sample"], report, evaluator(report))
        return

    api_key = load_api_key()
    if not api_key:
        raise SystemExit("No Gemini API key found in .streamlit/secrets.toml or the GEMINI_API_KEY variable.")

    RESULTS.mkdir(exist_ok=True)
    names = ["flawed", "strong"] if args.sample == "all" else [args.sample]
    for name in names:
        file_name, evaluator = EVALUATORS[name]
        prd = (SAMPLES / file_name).read_text(encoding="utf-8")
        report = agent.assess_prd(prd, api_key, args.model)
        result = evaluator(report)
        print_result(name, report, result)
        stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        out = RESULTS / f"{stamp}_{name}_v{report.prompt_version}.json"
        out.write_text(json.dumps({"sample": name, "result": result, "report": report.model_dump()},
                                  indent=2), encoding="utf-8")
        print(f"Saved to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
