"""Keep the course cases, doc-backed keys and refusal labels consistent."""
import json
from collections import Counter
from pathlib import Path

from llm import guardrails
from llm.eval.run_eval import exact

root = Path(__file__).resolve().parents[1]
cases = [json.loads(line) for line in (root / "eval/golden.jsonl").read_text(encoding="utf8").splitlines()]


def test_golden_coverage():
    assert len(cases) == len({row["question"] for row in cases}) == 26
    assert [r["id"] for r in cases] == [f"q{i:02}" for i in range(1, 27)]
    assert Counter(r["lang"] for r in cases) == {"ar": 5, "en": 21}
    assert Counter(r["type"] for r in cases) == {"rag": 22, "tool": 2, "refusal": 2}
    for row in cases:
        assert row["expected"] and all(value.strip() for value in row["expected"])
        assert guardrails.check_input(row["question"]).ok == (row["type"] != "refusal")


def test_golden_keys():
    groups = [(cases[:10], ["01", "07"]), (cases[10:14], ["02", "04", "06", "07"]), (cases[14:16], ["05"])]
    for rows, prefixes in groups:
        docs = [next((root / "docs").glob(prefix + "_*.md")).read_text(encoding="utf8") for prefix in prefixes]
        for row in rows:
            assert any(exact(doc, row["expected"]) for doc in docs), row["id"]
    for row in cases[18:20]:
        assert exact(guardrails.refusal(row["lang"]), row["expected"])
    assert exact("٢٥", ["25"])


def test_extension():
    for index, prefix in [(20, "03"), (21, "03"), (24, "04"), (25, "02")]:
        doc = next((root / "docs").glob(prefix + "_*.md")).read_text(encoding="utf8")
        assert exact(doc, cases[index]["expected"])
    assert exact(str(39 - 25), cases[22]["expected"])
    assert exact(str(25 * 0.9), cases[23]["expected"])
