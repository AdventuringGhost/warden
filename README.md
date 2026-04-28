<!-- Project overview — full write-up in docs/case-study.md and docs/portfolio-post.md -->

# Project Warden

Self-healing Kubernetes security agent. Detects threats at two layers — OPA Gatekeeper at admission, Falco at runtime — triages alerts with Claude Sonnet, auto-patches low-severity issues, and gates high-severity responses on human approval.

**Built by Skipper** · [adventuringghost.com](https://adventuringghost.com)

## Architecture

```
OPA Gatekeeper  →  blocks non-compliant pod specs at admission
Falco           →  detects runtime threats (shell exec, privilege escalation, sensitive file reads)
Alertmanager    →  routes alerts to Warden via webhook
Warden Agent    →  Claude Sonnet triages → auto-patch (low) | approval gate (high)
```

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your values
python -m agent.main
```

## Run Tests

```bash
pytest tests/ -v
```

## Infrastructure

> **Never run `terraform apply` without explicit approval.** Always review `terraform plan` output first.

```bash
cd infra
terraform init
terraform plan   # review — do not apply without approval
```

## Deploy Kubernetes Policies

```bash
kubectl apply -f k8s/opa-templates.yaml
kubectl apply -f k8s/opa-constraints.yaml
helm install falco falcosecurity/falco -f k8s/falco-values.yaml
```

## Test OPA Enforcement

```bash
kubectl apply -f k8s/test-pod-bad.yaml    # should be blocked by OPA
kubectl apply -f k8s/test-pod-good.yaml   # should succeed
```

## Stack

| Layer | Technology |
|---|---|
| Cluster | k3s (local) / AKS (production) |
| Admission control | OPA Gatekeeper |
| Runtime security | Falco |
| Metrics | Prometheus |
| AI triage | Claude Sonnet (`claude-sonnet-4-6`) |
| Infrastructure | Terraform |
| Secrets | Azure Key Vault |
| CI/CD | Azure Pipelines |

## License

MIT
