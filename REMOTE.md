# Private GitHub evidence

[Repository](https://github.com/halaramismadi-coder/ai381-lab6) / [Actions](https://github.com/halaramismadi-coder/ai381-lab6/actions) / [Private image](https://github.com/users/halaramismadi-coder/packages/container/package/ai381-lab6-llm)

| Evidence | Outcome |
|---|---|
| [Implementation PR](https://github.com/halaramismadi-coder/ai381-lab6/pull/1) / [gate](https://github.com/halaramismadi-coder/ai381-lab6/actions/runs/51835284385) | Merged after 18/18. An earlier Windows script policy failure was resolved with process-scoped RemoteSigned. |
| [Demo PR](https://github.com/halaramismadi-coder/ai381-lab6/pull/2) / [threshold alone](https://github.com/halaramismadi-coder/ai381-lab6/actions/runs/51838755236) / [expanded gate](https://github.com/halaramismadi-coder/ai381-lab6/actions/runs/51839428021) | Closed unmerged. First passed and then failed for quality on new policy coverage. |
| [Image fix](https://github.com/halaramismadi-coder/ai381-lab6/pull/3) / [build and push](https://github.com/halaramismadi-coder/ai381-lab6/actions/runs/51839369879) | Two denied logins preceded a successful scoped push using temporary Docker configuration. The image workflow runs only by owner dispatch on main. |

Tag `ghcr.io/halaramismadi-coder/ai381-lab6-llm:7398504` identifies the image build commit. Compare the push log with private push-digest.txt, ghcr-pull.txt and published/identity.txt. Docker reused cached layers during the authenticated pull.

## Recheck from the local project

Use a signed-in account with private package read access. Preserve evidence before repeating any benchmark. scripts/serve.py writes the original 8003 filenames and temporarily stops the ai381six Compose stack.

~~~powershell
gh repo view halaramismadi-coder/ai381-lab6 --json visibility,viewerPermission
gh run view 51835284385 --repo halaramismadi-coder/ai381-lab6
gh run view 51839428021 --repo halaramismadi-coder/ai381-lab6 --log-failed | Select-String 'FAILED: quality|exact_match|threshold'
$image = 'ghcr.io/halaramismadi-coder/ai381-lab6-llm@sha256:df15072096bfb4066a2bc2a89404f01448f573f8ed0d7d5aa40c11c0f3420eb3'
docker image inspect $image --format '{{json .RepoDigests}}'
~~~

The original local main contains deployment triggers. Keep it local. Base future GitHub changes on origin/main. The initial remote snapshot excluded the original history, private evidence, local settings, virtual environment and course downloads.

The Windows self-hosted runner was removed after the jobs. Replays need a trusted owner-only runner labelled ai381six, alongside AI381_Lab6_Starter and evidence under the same parent, with the default _work folder, Docker Desktop, Git and the local project .venv. Start the CPU gateway first. The eval job uses localhost:8001, saves ci-RUNID-ATTEMPT.json privately and skips tool questions. Review code before running on a self-hosted machine. No hosted minutes or Actions artifact storage were used.
