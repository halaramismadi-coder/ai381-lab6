# Private GitHub recovery

No authenticated gh session was available. Run in the project after gh is installed and authenticated with repository, workflow and package permissions. First check personal billing for enough unused included minutes and package storage and a zero paid budget. Stop if unavailable. Never push the starter main directly. Its automatic workflows include deployment. Use a clean initial snapshot with only the reviewed, manual image workflow and PR gate. Keep this local history for provenance.

```powershell
. .\scripts\lab.ps1
gh auth status
Confirm-LabExit
$owner = gh api user --jq .login
Confirm-LabExit
$repo = "$owner/ai381-lab6"
git switch lab6
Confirm-LabExit
git status --short
git ls-files .github/workflows
git diff main lab6 -- .github/workflows
# Create a parentless, workflow-free base locally, without touching the working tree
$empty = python -c "import subprocess; print(subprocess.check_output(['git','mktree'],input=b'').decode().strip())"
$baseCommit = git commit-tree $empty -m 'Initialize private Lab 6 repository'
Confirm-LabExit
$tip = git rev-parse 'lab6^{tree}'
$review = git commit-tree $tip -p $baseCommit -m 'Review Lab 6 starter and local Option B changes'
Confirm-LabExit
git diff --stat $baseCommit $review
gh repo create $repo --private --source . --remote origin
Confirm-LabExit
git push origin "${baseCommit}:refs/heads/main"
Confirm-LabExit
git push origin "${review}:refs/heads/lab6"
Confirm-LabExit
gh pr create --head lab6 --base main --title 'Lab 6 local Option B' --body 'Review runner-local evaluation and lab changes'
Confirm-LabExit
gh pr checks lab6 --watch --fail-fast
Confirm-LabExit
gh pr checks lab6 --json name,state,link
# Only after confirming eval exists and passed and reviewing all changes
gh pr merge lab6 --merge --match-head-commit $review
Confirm-LabExit
git fetch origin main
$sha = git rev-parse origin/main
gh workflow run llm-image.yml --ref main
Confirm-LabExit
$id = $null
for ($i=0; $i -lt 20 -and !$id; $i++) {
  Start-Sleep 5
  $id = gh run list --workflow llm-image.yml --event workflow_dispatch --commit $sha --limit 1 --json databaseId --jq '.[0].databaseId'
}
if (!$id) {throw 'No dispatch found'}
gh run watch $id --exit-status
Confirm-LabExit
gh run view $id --json url,headSha,conclusion
$tag = "ghcr.io/$($repo.ToLower())-llm:$($sha.Substring(0,7))"
$env:DOCKER_CONFIG = "$base\evidence\docker-private"
New-Item -ItemType Directory -Force $env:DOCKER_CONFIG | Out-Null
try {
  gh auth token | docker login ghcr.io --username $owner --password-stdin
  Confirm-LabExit
  docker pull $tag
  Confirm-LabExit
  $digest = docker inspect --format '{{index .RepoDigests 0}}' $tag
  Confirm-LabExit
  "$id $tag $digest" | Set-Content ../evidence/ghcr.txt
} finally {
  docker logout ghcr.io
  Remove-Item Env:DOCKER_CONFIG
}
python scripts/serve.py $digest
Confirm-LabExit
```

Archive the provisional port 8003 files before the official run. Compare the pull digest with the push log. Keep the repo private and confirm grader access. For the demonstration use a new branch off the merged remote main.

```powershell
git switch -c quality-demo origin/main
Confirm-LabExit
$p = '.github/workflows/llm-eval.yml'
[IO.File]::WriteAllText((Resolve-Path $p), ((Get-Content $p -Raw) -replace 'MIN_QUALITY: "[0-9.]+"','MIN_QUALITY: "0.99"'))
git add $p
git diff --cached
git commit -m 'Demonstrate strict quality threshold only'
Confirm-LabExit
git push origin quality-demo
Confirm-LabExit
gh pr create --head quality-demo --base main --title 'Quality demonstration only' --body 'Do not merge'
Confirm-LabExit
gh pr checks quality-demo --watch
$checkExit = $LASTEXITCODE
gh pr checks quality-demo --json name,state,link
$run = gh run list --workflow llm-eval.yml --branch quality-demo --limit 1 --json databaseId --jq '.[0].databaseId'
gh run view $run --log-failed | Select-String 'exact_match|judge|threshold|FAILED: quality'
# Only count a nonzero check with a real below-threshold summary as evidence
gh pr close quality-demo
Confirm-LabExit
git switch lab6
```
