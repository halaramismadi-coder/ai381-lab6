"""Run sequentially and preserve both reports, including quality failures."""

import json
import statistics
import subprocess
import sys
from pathlib import Path

folder = Path("../evidence/final")
folder.mkdir(parents=True, exist_ok=True)
for label, flags in [("exact", ["--no-judge"]), ("judged", [])]:
    path = folder / (label + ".json")
    if not path.exists():
        with (folder / (label + ".log")).open("w", encoding="utf8") as log:
            status = subprocess.run(
                [sys.executable, "-u", "-m", "llm.eval.run_eval", *flags, "--out", str(path)],
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=3600,
            )
        (folder / (label + ".exit")).write_text(str(status.returncode))
    if not path.exists():
        raise RuntimeError(f"Check {label}.log")
    data = json.loads(path.read_text(encoding="utf8"))
    print(label, (folder / (label + ".exit")).read_text(), data["summary"])
    for group in ("en", "ar", "ci"):
        rows = [r for r in data["results"] if (r["type"] != "tool" if group == "ci" else r["lang"] == group)]
        print(
            group,
            len(rows),
            statistics.mean(r["exact"] for r in rows),
            statistics.mean(r["judge"] for r in rows) if not flags else "-",
        )
