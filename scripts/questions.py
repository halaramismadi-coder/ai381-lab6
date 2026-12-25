"""Run starter examples once per evidence directory and inspect actual MLflow spans."""

import json
import os
import subprocess
import sys
from pathlib import Path

folder = Path("../evidence/final")
folder.mkdir(parents=True, exist_ok=True)

questions = {
    "en": "How much does the Fiber 100 plan cost?",
    "ar": "كم تكلفة باقة الألياف 100 شهرياً؟",
    "churn": "Will a customer with 5 months tenure, 89.9 charges, month-to-month, fiber, 3 support calls leave?",
}
for name, question in questions.items():
    path = folder / f"{name}.json"
    if not path.exists():
        response = subprocess.check_output([sys.executable, "-m", "llm.agent", question], encoding="utf8", timeout=900)
        json.loads(response)
        path.write_text(response, encoding="utf8")
    print(path.read_text(encoding="utf8"), flush=True)


def has_prediction(path):
    return any("churn_probability" in call["result"] for call in json.loads(path.read_text(encoding="utf8"))["tool_calls"])


if not has_prediction(path):
    retry = folder / "explicit.json"
    if not retry.exists():
        response = subprocess.check_output(
            [sys.executable, "-m", "llm.agent", "Call predict_churn now. " + questions["churn"]],
            encoding="utf8",
            timeout=900,
        )
        json.loads(response)
        retry.write_text(response, encoding="utf8")
    print("Explicit retry", retry.read_text(encoding="utf8"))
    if not has_prediction(retry):
        raise RuntimeError("No real prediction, check the service")


def verify_trace():
    import mlflow

    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    experiment = mlflow.get_experiment_by_name("lab6-agent")
    traces = mlflow.search_traces(experiment_ids=[experiment.experiment_id], return_type="list", max_results=10)
    for trace in traces:
        spans = trace.data.spans
        if not any(s.name == "predict_churn" and s.outputs for s in spans):
            continue
        print(experiment.experiment_id, trace.info.trace_id)
        (folder / "trace.json").write_text(trace.to_json(), encoding="utf8")
        for s in spans:
            print(s.name, s.span_type, bool(s.inputs), bool(s.outputs), s.attributes.get("mlflow.chat.tokenUsage"))
        break
    else:
        raise RuntimeError("No saved tool span")


verify_trace()
