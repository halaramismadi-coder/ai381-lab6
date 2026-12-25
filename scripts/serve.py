"""From project root, pass an already pulled image for Option B."""

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

out = Path("../evidence")
model = "qwen2.5:3b"
compose = ["docker", "compose", "-p", "ai381six", "-f", "llm/docker-compose.yml"]


def run(*cmd, timeout=1200):
    return subprocess.check_output(cmd, timeout=timeout, encoding="utf8").strip()


def request(port, path, data=None):
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(
        f"http://localhost:{port}/v1/{path}", data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=850 if data else 3) as response:
        return json.load(response)


def measure(port, start):
    for _ in range(100):
        try:
            models = request(port, "models")
            if any(m["id"] == model for m in models["data"]):
                break
        except OSError:
            pass
        time.sleep(0.5)
    else:
        raise RuntimeError("Model missing")
    ready = time.perf_counter() - start
    result = request(
        port,
        "chat/completions",
        dict(model=model, messages=[dict(role="user", content="What is two plus two?")], temperature=0, max_tokens=32),
    )
    elapsed = time.perf_counter() - start
    assert result["choices"][0]["message"]["content"].strip()
    info = dict(models=models, chat=result)
    if port == 8003:
        info.update(models_seconds=ready, answer_seconds=elapsed)
        info["limits"] = run("docker", "inspect", "-f", "{{.HostConfig.NanoCpus}} {{.HostConfig.Memory}}", "ai381six-sized")
    else:
        info["processor"] = run(*compose, "exec", "-T", "ollama", "ollama", "ps")
    (out / f"{port}.json").write_text(json.dumps(info, indent=2))
    args = [] if port == 8001 else ["--base-url", "http://localhost:8003/v1", "--model", model, "--cost-per-hour", "0.216"]
    report = run(sys.executable, "-m", "llm.benchmark", *args, timeout=2400)
    print(report)
    (out / f"bench{port}.txt").write_text(report)


if len(sys.argv) == 1:
    cid = run(*compose, "ps", "-aq", "model-pull")
    assert cid and run("docker", "wait", cid, timeout=2400) == "0"
    measure(8001, time.perf_counter())
else:
    image = sys.argv[1]
    run("docker", "image", "inspect", image)
    run(*compose, "stop")
    try:
        start = time.perf_counter()
        cid = run(
            "docker",
            "run",
            "--rm",
            "-d",
            "--name",
            "ai381six-sized",
            "--cpus",
            "2",
            "--memory",
            "4g",
            "-p",
            "127.0.0.1:8003:11434",
            image,
        )
        try:
            measure(8003, start)
        finally:
            run("docker", "stop", cid)
    finally:
        run(*compose, "up", "-d")
