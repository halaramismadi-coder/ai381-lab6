# Recording guide · target 6 min 45 s

Record alone with your own voice and webcam visible throughout. Use MP4, 720p or higher and at least 14 pt terminal text. Speak English or Arabic. Say each checkpoint number aloud. Hold each result for at least five seconds. Prepare the tabs and evidence before starting. Run the first section of RUN.md and set the agent model in that shell.

~~~powershell
$env:LLM_MODEL='qwen2.5:1.5b'
$e = '..\evidence'
~~~

## 0 · 0:00–0:30 · Identity

Open your e-learning profile yourself from the top-right menu. Show [name] and [student ID] for at least five seconds, show your face and say [name], [student ID], Lab 6 and [recording date]. Replace the placeholder in your private terminal only.

~~~powershell
Write-Output "AI381 <StudentID> $(Get-Date)"
~~~

Disclose use of the supplied Lab 6 starter because no Lab 5 copy was supplied here. Explain AI assistance with implementation, execution, debugging and documentation. Describe what you personally reviewed and can explain.

## 1 · 0:30–1:15 · Serving

~~~powershell
Invoke-RestMethod http://localhost:8001/v1/models | ConvertTo-Json
(Get-Content "$e/8001.json" -Raw | ConvertFrom-Json).processor
Get-Content "$e/bench8001.txt"
~~~

Explain the Ollama CPU fallback, 4.8 GiB Docker limit and the two-slot benchmark. Show the 0.19 to 13.66 s median TTFT change. Explain why four simultaneous clients can increase total output and still wait longer.

## 2 · 1:15–2:10 · Local Option B

~~~powershell
Get-Content .github/workflows/llm-image.yml
Get-Content "$e/8003.json" -Tail 5
Get-Content "$e/bench8003.txt"
Get-Content COST.md -Tail 15
~~~

Show the provisional build and lack of a public endpoint. Only show a GHCR run if later verified. Contrast readiness at 9.04 s with first complete answer at 252.20 s. Explain the assumed hourly rate and why 4.5 tokens/s gives roughly $13 per million.

## 3 · 2:10–3:35 · Tool and tracing

~~~powershell
Invoke-RestMethod http://localhost:8080/predict -Method Post -ContentType application/json -InFile sample_request.json
Get-Content "$e/final/churn.json" -Encoding utf8
Get-Content "$e/final/ar.json" -Encoding utf8
~~~

Explain the failed forward, explicit retry and later warm retry of the original question after a timeout. Use final/tool.png if the tracking server is stopped. In MLflow open lab6-agent and trace tr-d750cd5c58619d6ef36153a3083bc215. Expand retrieve, first Completions, predict_churn and final Completions. Verify 479+56 and 562+54 tokens. Match the tool's 0.827 with 82.7%. Point out the invented file citation and how the initial English reply to Arabic changed after prompt revision. Explain the smaller agent model.

## 4 · 3:35–4:35 · Quality gate

~~~powershell
Get-Content "$e/final-eval.log"
Get-Content EVALUATION.md -Tail 16
Get-Content "$e/strict.log" | Select-String 'exact_match|threshold|FAILED: quality'
Get-Content .github/workflows/llm-eval.yml | Select-String 'MIN_QUALITY|--types|LLM_MODEL'
~~~

Compare the two languages and one concrete error. Explain the substring rule and the same-model judge. Show the original local quality failure and the final 3B pass at both thresholds. Show verified PR checks if available. Label local runs as local and identify any missing PR evidence.

## 5 · 4:35–5:40 · Refusals and monitoring

~~~powershell
Get-Content "$e/guard.log" | Select-String 'model calls|passed'
Get-Content llm/guardrails.py -Encoding utf8 | Select-String 'disable|disregard|تجاوز'
(Get-Content monitoring/dashboard.json -Raw | ConvertFrom-Json).panels | Select-Object -Last 2 | ForEach-Object {$_.targets[0].expr}
~~~

Explain zero client calls for long input, synthetic email and both languages. Mention paraphrase bypass and false positives for quoted attacks. Show grafana.png and queries.json. Explain why the screenshot contains duplicate panels and how the cleaned export removes them. Explain rate versus p95.

## 6 · 5:40–6:45 · Personal reflection

Use your own words. Choose examples that show why a result occurred and what you would change.

- Which concurrency would you offer for an interactive customer chat? How would the answer change for a batch job?
- Why could a successful model-list check mislead a scale-to-zero readiness probe?
- What did the failed tool span reveal that a fluent answer could hide? How could you validate citations?
- How can a correct price earn exact-match credit despite answering in the wrong language? What independent check would you add?
- Which memory compromise affected reproducibility most? Explain a cost and a benefit.

## Private handoff

Name the file StudentID_FirstName_LastName_Lab6.mp4 using your JUST name without spaces. Check playback, duration and repository access. Personally use AI381 MLOPs in Teams, Assignments → this lab → Add work, attach one video and paste the repository link, then Turn in. Keep identity and recording out of Git. The local PDF lists 26 December 2026 at 11:59 PM.
