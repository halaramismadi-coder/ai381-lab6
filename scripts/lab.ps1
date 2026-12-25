$ErrorActionPreference = 'Stop'
$base = (Resolve-Path "$PSScriptRoot\..\..").Path
$env:Path = "$base\bin;$base\AI381_Lab6_Starter\.venv\Scripts;$env:Path"
$env:KUBECONFIG = "$base\evidence\kube"
$env:MINIKUBE_HOME = "$base\evidence"
$env:PYTHONUTF8 = '1'
$env:MLFLOW_TRACKING_URI = 'http://localhost:5000'
$env:CHURN_API_URL = 'http://localhost:8080'
$env:MLFLOW_DISABLE_TELEMETRY = 'true'
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
function Confirm-LabExit { if ($LASTEXITCODE -ne 0) { throw "Exit $LASTEXITCODE" } }
function Start-LabChurn {
    minikube -p ai381six image load ai381six-churn:v1
    Confirm-LabExit
    kubectl --context ai381six apply -f deploy/base/namespace.yaml
    Confirm-LabExit
    $manifest = (Get-Content deploy/base/deployment.yaml -Raw).Replace('image: churn-api','image: ai381six-churn:v1').Replace('replicas: 2','replicas: 1')
    $manifest = $manifest.Replace('maxUnavailable: 0, maxSurge: 1','maxUnavailable: 1, maxSurge: 0').Replace('failureThreshold: 30','failureThreshold: 180').Replace('failureThreshold: 3','failureThreshold: 30')
    $manifest.Replace('periodSeconds: 5',"periodSeconds: 10`n            timeoutSeconds: 8") | kubectl --context ai381six -n churn apply -f - -f deploy/base/service.yaml
    Confirm-LabExit
    kubectl --context ai381six -n churn rollout status deployment/churn-api --timeout=600s
    Confirm-LabExit
}
function Start-LabForward($namespace,$service,$ports) {
    $proc = Start-Process kubectl -ArgumentList "--context ai381six -n $namespace port-forward svc/$service $ports" -WindowStyle Hidden -PassThru -RedirectStandardError "$base\evidence\$service.err"
    $proc.Id | Set-Content "$base\evidence\$service.pid"
    Start-Sleep 3
    if ($proc.HasExited) { throw "Forward failed for $service" }
}
function Install-LabMonitoring {
    $chart = (Get-ChildItem "$base\bin\kube-prometheus-stack-*.tgz" | Select-Object -First 1).FullName
    $release = helm list -n monitoring --kube-context ai381six --filter '^monitoring$' -q
    Confirm-LabExit
    if ($release -eq 'monitoring') {
        kubectl --context ai381six -n monitoring scale deployment/monitoring-grafana deployment/monitoring-kube-prometheus-operator deployment/monitoring-kube-state-metrics --replicas=1
        Confirm-LabExit
        kubectl --context ai381six -n monitoring scale statefulset/prometheus-monitoring-kube-prometheus-prometheus --replicas=1
        Confirm-LabExit
    }
    helm upgrade --install monitoring $chart --kube-context ai381six -n monitoring --create-namespace -f monitoring/values.yaml -f monitoring/values-llm.yaml --set alertmanager.enabled=false --timeout 15m --wait
    Confirm-LabExit
    kubectl --context ai381six apply -f monitoring/dashboard-configmap.yaml -n monitoring
    Confirm-LabExit
    kubectl --context ai381six apply -f deploy/base/servicemonitor.yaml -n churn
    Confirm-LabExit
}
