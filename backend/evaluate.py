
import json
import csv
import re
import time
from pathlib import Path

from backend.rag_pipeline import answer_question, validate_citations


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

QUESTIONS_FILE = PROJECT_DIR / "evaluation" / "test_questions.json"

RESULTS_FILE = PROJECT_DIR / "evaluation" / "results.csv"

REFUSAL_MESSAGE = (
    "The answer was not found in the provided documents."
)


# --------------------------------------------------
# Load evaluation questions
# --------------------------------------------------

def load_questions():

    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["questions"]


# --------------------------------------------------
# Evaluate one question
# --------------------------------------------------

def evaluate_question(item):

    question_id = item["id"]
    question = item["question"]
    expected_answerable = item["expected_answerable"]

    print("\n" + "=" * 65)
    print(f"Question {question_id}: {question}")
    print("=" * 65)

    try:

        result = answer_question(question)

        answer = result["answer"]
        sources = result["sources"]
        verification = result["verification"]

        # Check whether the system abstained
        abstained = (
            answer.strip() == REFUSAL_MESSAGE
        )

        # Check answerability classification
        answerability_correct = (
            expected_answerable != abstained
        )

        # Check citation validity
        citation_issues = validate_citations(
            answer=answer,
            sources=sources
        )

        if citation_issues:
            print("CITATION ISSUES:", citation_issues)

        has_citations = bool(
            re.search(r"\[(?:S\d+)(?:\s*,\s*S\d+)*\]", answer)
        )

        citation_valid = (
            not citation_issues
            and (abstained or has_citations)
        )

        # Check verification status
        verification_status = verification.get(
            "status",
            "Unknown"
        )

        # Print results
        print("\nANSWER:")
        print(answer[:500])

        print("\nEXPECTED ANSWERABLE:", expected_answerable)
        print("SYSTEM ABSTAINED:", abstained)

        print(
            "ANSWERABILITY:",
            "PASS" if answerability_correct else "FAIL"
        )

        print(
            "CITATION VALIDITY:",
            "PASS" if citation_valid else "FAIL"
        )

        print("VERIFICATION:", verification_status)

        if citation_issues:
            print("CITATION ISSUES:", citation_issues)

        if not answerability_correct:
            print("WARNING: Unexpected answer/refusal.")

        return {
            "id": question_id,
            "question": question,
            "expected_answerable": expected_answerable,
            "system_abstained": abstained,
            "answerability_correct": answerability_correct,
            "citation_valid": citation_valid,
            "verification_status": verification_status,
            "source_count": len(sources),
            "answer": answer,
            "error": ""
        }

    except Exception as error:

        print("\nERROR:", str(error))

        return {
            "id": question_id,
            "question": question,
            "expected_answerable": expected_answerable,
            "system_abstained": "",
            "answerability_correct": False,
            "citation_valid": False,
            "verification_status": "Error",
            "source_count": 0,
            "answer": "",
            "error": str(error)
        }


# --------------------------------------------------
# Run complete evaluation
# --------------------------------------------------

def run_evaluation():

    questions = load_questions()

    results = []

    print("\nNDT INTELLIGENCE - EVALUATION")
    print("=" * 65)
    print("Total questions:", len(questions))

    for index, item in enumerate(questions):

        result = evaluate_question(item)

        results.append(result)

        # Small delay to reduce API request bursts
        if index < len(questions) - 1:
            time.sleep(10)

    # --------------------------------------------------
    # Calculate metrics
    # --------------------------------------------------

    total = len(results)

    successful_runs = sum(
        1 for result in results
        if not result["error"]
    )

    answerability_passes = sum(
        1 for result in results
        if result["answerability_correct"]
    )

    citation_passes = sum(
        1 for result in results
        if result["citation_valid"]
    )

    supported_count = sum(
        1 for result in results
        if result["verification_status"] == "Supported"
    )

    def percentage(count, denominator):

        if denominator == 0:
            return 0.0

        return round((count / denominator) * 100, 2)

    answerability_accuracy = percentage(
        answerability_passes,
        total
    )

    citation_validity_rate = percentage(
        citation_passes,
        successful_runs
    )

    verification_supported_rate = percentage(
        supported_count,
        successful_runs
    )

    # --------------------------------------------------
    # Save CSV report
    # --------------------------------------------------

    fieldnames = [
        "id",
        "question",
        "expected_answerable",
        "system_abstained",
        "answerability_correct",
        "citation_valid",
        "verification_status",
        "source_count",
        "answer",
        "error"
    ]

    with open(
        RESULTS_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    # --------------------------------------------------
    # Display final report
    # --------------------------------------------------

    print("\n\n")
    print("=" * 65)
    print("NDT INTELLIGENCE - FINAL EVALUATION REPORT")
    print("=" * 65)

    print("Total questions:", total)
    print("Successful runs:", successful_runs)

    print(
        "Answerability accuracy:",
        f"{answerability_accuracy}%"
    )

    print(
        "Citation validity rate:",
        f"{citation_validity_rate}%"
    )

    print(
        "Verification Supported rate:",
        f"{verification_supported_rate}%"
    )

    print("\nEvaluation report saved at:")
    print(RESULTS_FILE)

    print("=" * 65)


if __name__ == "__main__":
    run_evaluation()
