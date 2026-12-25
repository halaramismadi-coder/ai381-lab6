# Windows runbook

Start in C:\AI381-Lab6\AI381_Lab6_Starter in a PowerShell session. All commands use the existing project, evidence and named Docker volumes. Start a process-local shell for the locally written script if the default policy is Restricted.

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned
Set-Location C:\AI381-Lab6\AI381_Lab6_Starter
. .\scripts\lab.ps1
git status --short
python -m pip check
python -m pytest llm/tests -q
Confirm-LabExit
~~~

If dependencies are missing, use the existing venv with the following commands.

~~~powershell
if (!(Test-Path .venv\Scripts\python.exe)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe -m pip install --retries 2 -r requirements-dev.txt -r requirements-llm.txt playwright
Confirm-LabExit
~~~

## Serving

Use the CPU path on this AMD laptop. Close memory-heavy applications first. Keep Docker in Linux mode. The chooser recommends at least 5 GiB. The optional vLLM profile needs more memory. Reuse bench8001.txt and bench8003.txt unless making fresh measurements. Copy the existing benchmark and corresponding port JSON into a dated evidence subfolder before a new measurement.

~~~powershell
python -m llm.choose_model
Confirm-LabExit
docker compose -p ai381six -f llm/docker-compose.yml up -d
Confirm-LabExit
docker compose -p ai381six -f llm/docker-compose.yml ps -a
python scripts/serve.py
Confirm-LabExit
docker build -f llm/Dockerfile -t ai381six-llm:provisional llm
Confirm-LabExit
python scripts/serve.py ai381six-llm:provisional
Confirm-LabExit
~~~

The helper waits for model-pull, checks models and chat and runs the standard eight requests at each concurrency. With an image argument it stops only ai381six Compose, times from before docker run, uses two CPUs and 4 GiB on loopback 8003, runs the priced benchmark, stops its temporary container and restores Compose. See REMOTE.md for the required GHCR replacement. If interrupted check docker ps and restore with the up command above.

To reproduce the CI subset locally with the restored 3B gateway and Minikube stopped, use a fresh shell with the project venv. Unset MLFLOW_TRACKING_URI for the local CI substitute when the tracking container is stopped. The runner uses Ollama directly. These local commands use the gateway. The second command should only be counted as a quality failure when its JSON was written and the summary reports a below-threshold score.

~~~powershell
Remove-Item Env:MLFLOW_TRACKING_URI -ErrorAction SilentlyContinue
$env:LLM_MODEL='qwen2.5:3b'
python -m llm.eval.run_eval --types rag,refusal --threshold 0.83 --out ../evidence/gate-repeat.json
$LASTEXITCODE
python -m llm.eval.run_eval --types rag,refusal --threshold 0.99 --out ../evidence/strict-repeat.json
$LASTEXITCODE
~~~

## Churn, tracking and evaluation

Restore the variables from the helper if this shell was used for the gate.

~~~powershell
. .\scripts\lab.ps1
~~~

For the recorded low-memory agent run, use the following override after the benchmarks. Start components sequentially. The first deployment took longer under memory pressure. If startup times out, check node and pod readiness before retrying. Stop MLflow and unload the model before starting Helm. Resume MLflow before running questions.

~~~powershell
docker compose -p ai381six -f llm/docker-compose.yml -f llm/lean.yml up -d ollama llm-gateway
Confirm-LabExit
$env:LLM_MODEL='qwen2.5:1.5b'
curl.exe -fsS --retry 20 --retry-all-errors --retry-delay 3 localhost:8001/v1/models
Confirm-LabExit
docker exec ai381six-ollama-1 ollama pull $env:LLM_MODEL
Confirm-LabExit
~~~


~~~powershell
minikube start -p ai381six --driver=docker --memory=2800 --cpus=2 --keep-context --wait-timeout=8m
Confirm-LabExit
kubectl --context ai381six -n churn get pods
# Suspend only this lab's monitoring replicas if the chart is already deployed
if ((helm list -n monitoring --kube-context ai381six --filter '^monitoring$' -q) -eq 'monitoring') {
    kubectl --context ai381six -n monitoring scale deployment/monitoring-grafana deployment/monitoring-kube-prometheus-operator deployment/monitoring-kube-state-metrics --replicas=0
    kubectl --context ai381six -n monitoring scale statefulset/prometheus-monitoring-kube-prometheus-prometheus --replicas=0
}
# If previously scaled down for monitoring
kubectl --context ai381six -n churn scale deployment/churn-api --replicas=1
kubectl --context ai381six -n churn rollout status deployment/churn-api --timeout=5m
# Only if the deployment is absent
docker image inspect ai381six-churn:v1 --format '{{.Id}}'
if ($LASTEXITCODE) { docker build -t ai381six-churn:v1 .; Confirm-LabExit }
Start-LabChurn
# Start forwards only when their ports are free
Start-LabForward churn churn-api 8080:80
Invoke-RestMethod "$env:CHURN_API_URL/predict" -Method Post -ContentType application/json -InFile sample_request.json
docker compose -p ai381sixtracking up -d mlflow
Confirm-LabExit
curl.exe -fsS --retry 30 --retry-all-errors --retry-delay 4 http://localhost:5000/health
Confirm-LabExit
python scripts/questions.py
Confirm-LabExit
python scripts/capture.py
Confirm-LabExit
python scripts/evaluate.py
Confirm-LabExit
~~~

Questions and evaluation reuse their JSON files under ../evidence/final. To refresh results, first archive en.json, ar.json, churn.json, explicit.json, trace.json, exact.* and judged.* in a fresh evidence subfolder. The evaluation helper preserves the individual native exits even for a below-threshold run. In MLflow select lab6-agent, Traces, the churn question and each span. Inspect the actual model arguments and outputs before presenting.

## Monitoring

On this laptop, avoid simultaneous cold starts. After the tool demo stop tracking, scale churn down and unload the agent model. The 0.5B model only produces monitoring traffic. To restore churn use the scale-up command above and restart its forward. To return to the benchmark config remove the model override with Remove-Item Env:LLM_MODEL -ErrorAction SilentlyContinue and use the serving section.

~~~powershell
docker compose -p ai381sixtracking stop mlflow
kubectl --context ai381six -n churn scale deployment/churn-api --replicas=0
docker exec ai381six-ollama-1 ollama stop qwen2.5:1.5b
~~~

~~~powershell
Install-LabMonitoring
Start-LabForward monitoring monitoring-kube-prometheus-prometheus 9090:9090
Start-LabForward monitoring monitoring-grafana 3000:80
(Invoke-RestMethod http://localhost:9090/api/v1/targets).data.activeTargets | Where-Object {$_.labels.job -eq 'llm-gateway'} | Select-Object health,lastError,scrapeUrl
docker exec ai381six-ollama-1 ollama pull qwen2.5:0.5b
Confirm-LabExit
python -m llm.benchmark --model qwen2.5:0.5b --requests 3 --max-tokens 24
Confirm-LabExit
Start-Sleep 20
python scripts/monitor.py
Confirm-LabExit
(Get-Content monitoring/dashboard.json -Raw | ConvertFrom-Json).panels | Select-Object -Last 2 | ForEach-Object {
  $query = [uri]::EscapeDataString($_.targets[0].expr)
  (Invoke-RestMethod "http://localhost:9090/api/v1/query?query=$query").data.result.value
}
~~~

Use the Grafana dashboard at http://localhost:3000/d/ai381-churn with a private local login. Keep credentials and recordings of sign-in outside Git.

## Scoped cleanup

Stop port forwards only after matching their saved process IDs and command lines. Stop the profile and Compose services without deleting volumes.

~~~powershell
Get-ChildItem ..\evidence\*.pid | ForEach-Object {
  $forwardId = [int](Get-Content $_.FullName)
  $process = Get-CimInstance Win32_Process -Filter "ProcessId=$forwardId"
  if ($process.Name -eq 'kubectl.exe' -and $process.CommandLine -like "*--context ai381six *port-forward svc/$($_.BaseName) *") {
    Stop-Process -Id $forwardId
  }
}
docker compose -p ai381sixtracking stop mlflow
Confirm-LabExit
docker compose -p ai381six -f llm/docker-compose.yml stop
Confirm-LabExit
minikube -p ai381six stop
Confirm-LabExit
~~~
