"""Check Prometheus and export the actual Grafana dashboard without persisting credentials."""

import base64
import json
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

out = Path("../evidence")


def get(url, headers=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=30) as response:
        return json.load(response)


prom = "http://localhost:9090/api/v1/"
targets = [t for t in get(prom + "targets")["data"]["activeTargets"] if t["labels"]["job"] == "llm-gateway"]
print([(t["health"], t["lastError"]) for t in targets])
(out / "target.json").write_text(json.dumps(targets, indent=2))
assert targets and all(t["health"] == "up" for t in targets)
encoded = subprocess.check_output(
    [
        "kubectl",
        "--context",
        "ai381six",
        "-n",
        "monitoring",
        "get",
        "secret",
        "monitoring-grafana",
        "-o",
        "jsonpath={.data.admin-password}",
    ]
)
auth = base64.b64encode(b"admin:" + base64.b64decode(encoded)).decode()
dash = get("http://localhost:3000/api/dashboards/uid/ai381-churn", {"Authorization": "Basic " + auth})["dashboard"]
expected = json.loads(Path("monitoring/dashboard.json").read_text())
queries = []
for panel, original in zip(dash["panels"][-2:], expected["panels"][-2:]):
    expr = panel["targets"][0]["expr"]
    assert expr == original["targets"][0]["expr"]
    queries.append(expr)
assert len(queries) == 2
dash.pop("id", None)
(out / "grafana-export.json").write_text(json.dumps(dash, indent=2) + "\n")
values = {}
for query in queries:
    response = get(prom + "query?" + urllib.parse.urlencode({"query": query}))
    values[query] = response["data"]["result"]
    print(query, values[query])
(out / "queries.json").write_text(json.dumps(values, indent=2))
assert all(result and float(result[0]["value"][1]) > 0 for result in values.values())
