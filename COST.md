# COST.md · AI381 churn API (starter example)

Approximate list prices in USD for West Europe, rounded for teaching. Re-check the Azure pricing
calculator before you quote a number: prices and free grants change.

## Lab 3 and 4: Azure Container Apps (consumption plan, scale to zero)

| Item | Usage in a teaching week | Cost |
|---|---|---|
| churn-api, 0.5 vCPU / 1 GiB, about 5 active hours per week | about 9,000 vCPU-seconds and 18,000 GiB-seconds | inside the monthly free grant (180,000 vCPU-s, 360,000 GiB-s, 2M requests) |
| Log Analytics, 30-day retention | under 0.5 GB per month | about $1 |
| Storage account for Terraform state | a few KB | under $0.10 |
| **Total per month** | | **about $1** |

## Lab 5: the same deployment on AKS (estimate only: students do not create AKS)

| Item | Choice | Approximate monthly cost |
|---|---|---|
| Control plane | AKS Free tier (no uptime SLA) | $0 |
| Nodes | 2 × Standard_B2s (2 vCPU, 4 GiB), always on, 730 h | about $60–70 |
| Managed disks | 2 × 32 GB Standard SSD (OS) | about $5 |
| Load balancer + public IP | Standard | about $20 |
| Monitoring | Managed Prometheus + Grafana, small | about $10–20 |
| **Total per month** | | **about $95–115** |

## What this tells us

- A small, spiky API costs about 100 times less on Container Apps with scale to zero than on an always-on AKS cluster.
- AKS starts to pay off with many services, steady traffic, or needs that Container Apps cannot meet (custom operators, GPUs, service mesh).
- The biggest saving on AKS would be the cluster autoscaler plus spot nodes for non-critical work.

## Lab 6 CPU serving

Both runs used Ollama and qwen2.5:3b on a Ryzen 5 4500U. Option B is a provisional local Dockerfile build. There was no Azure deployment or GHCR run. The assumed Azure rate of $0.216/hour comes from the course starter and task instructions. No charges were incurred for these local runs.

| Run | Concurrent | Median TTFT s | Worst TTFT s | Aggregate output tokens/s | USD per million at assumed rate |
|---|---:|---:|---:|---:|---:|
| Laptop gateway | 1 | 0.19 | 1.19 | 8.0 | ~7.50 |
| Laptop gateway | 4 | 13.66 | 17.05 | 11.8 | ~5.08 |
| Local 2 CPU, 4 GiB | 1 | 2.50 | 18.79 | 2.3 | 25.70 |
| Local 2 CPU, 4 GiB | 4 | 43.19 | 46.60 | 4.5 | 13.28 |

USD per million output tokens = hourly rate × 1,000,000 / (aggregate tokens/s × 3600). At $0.216 this gives 60 divided by throughput. The priced benchmark used unrounded throughput internally. Laptop equivalents use displayed throughput for comparison only. Actual laptop electricity and hardware costs were not measured. Raw tables are in ../evidence/bench8001.txt and bench8003.txt. Both benchmarks warmed up first and sent eight streaming requests per level with a 128-token cap.

The sized container took 9.04 s to list the model and 252.20 s to finish its first answer, both from just before docker run with an already built image (../evidence/8003.json). Readiness alone missed about 243 seconds. The initial laptop probe timed out after 180 s under competing build load and was retried. These startup observations depend on host memory and disk cache. Neither benchmark measures a cloud network. The laptop used a gateway and the sized run accessed Ollama directly, so CPU limits alone cannot explain all differences.

With two parallel slots, four callers can queue. Aggregate throughput improved while median first-token delay rose sharply. Interactive users may prefer fewer simultaneous requests. At the sized concurrency-four rate, one busy hour buys roughly 16,200 output tokens. Idle paid time raises effective unit cost. Scale to zero can avoid idle compute charges but adds image and model startup delay to requests after inactivity. A hosted API costs less when its combined prompt and output bill for the actual traffic is below $0.216 times billable hours, especially for sporadic traffic. This comparison excludes storage, network and free allowances.
