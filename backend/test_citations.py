
from backend.rag_pipeline import validate_citations

sources = [
    {"source_id": "S1"},
    {"source_id": "S2"}
]

tests = [
    {
        "name": "Valid multiple citations",
        "answer": "Magnetic particle testing identifies flaws [S1, S2].",
        "expected_issues": False
    },
    {
        "name": "Invalid source ID",
        "answer": "Magnetic particle testing identifies flaws [S5].",
        "expected_issues": True
    },
    {
        "name": "Missing citation",
        "answer": "Magnetic particle testing identifies flaws in materials.",
        "expected_issues": True
    },
    {
        "name": "Sentence wrapped across lines",
        "answer": "Magnetic particle testing identifies flaws\nin materials [S1].",
        "expected_issues": False
    }
]

for test in tests:
    issues = validate_citations(test["answer"], sources)
    passed = bool(issues) == test["expected_issues"]

    print(
        test["name"],
        "PASS" if passed else "FAIL"
    )

    if issues:
        print("  Issues:", issues)
