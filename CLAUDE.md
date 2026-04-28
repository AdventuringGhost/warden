# Project Warden — CLAUDE.md

Self-healing Kubernetes security agent. Watches for threats via Falco (runtime) and OPA Gatekeeper (admission), triages alerts with Claude Sonnet, auto-patches low-severity issues, and requires human approval for high-severity responses.

**Built by Skipper** · [adventuringghost.com](https://adventuringghost.com)

---

## COST RULE — CRITICAL

**NEVER run `terraform apply` without explicit user approval.**

Always show the plan output (`terraform plan`) and wait for the user to confirm before applying any infrastructure changes. This rule has no exceptions — not for "small" changes, variable updates, or tag-only diffs. If in doubt, stop and ask.

---

## Stack

| Layer | Technology |
|---|---|
| Cluster | k3s (local dev) / AKS (production) |
| Admission control | OPA Gatekeeper |
| Runtime security | Falco |
| Metrics / alerting | Prometheus + Alertmanager |
| AI triage | Claude Sonnet (`claude-sonnet-4-6`) |
| Infrastructure | Terraform |
| Secrets | Azure Key Vault |
| CI/CD | Azure Pipelines |
| Language | Python 3.12 |

---

## Architecture

```
[Kubernetes Cluster]
  ├── OPA Gatekeeper    → blocks bad pod specs at admission (validating webhook)
  ├── Falco             → detects runtime threats via syscall monitoring
  └── Prometheus        → scrapes metrics, routes alerts via Alertmanager webhook

[Warden Agent]
  ├── Webhook receiver  → receives Alertmanager POSTs at /alerts
  ├── Triage (Claude)   → classifies severity, proposes remediation steps
  ├── Auto-patch        → LOW severity: apply remediation immediately
  └── Approval gate     → HIGH severity: notify human, block until approved
```

---

## Threat Layers

### Layer 1 — OPA Gatekeeper (admission)
Blocks non-compliant resources before they enter the cluster:
- Privileged containers
- Missing resource limits/requests
- Disallowed image registries
- Missing required labels (`app`, `owner`)

### Layer 2 — Falco (runtime)
Detects threats in running workloads:
- Shell spawned inside a container
- Unexpected outbound network connections
- Reads of sensitive files (`/etc/shadow`, `/proc/*/mem`)
- Privilege escalation attempts (setuid/setgid execution)

---

## Triage Severity Rules

| Severity | Examples | Action |
|---|---|---|
| **low** | Missing labels, resource limit violations, non-critical image policy | Auto-patch immediately |
| **high** | Shell exec in container, privilege escalation, crypto mining pattern, lateral movement | Page human, wait for approval |

---

## Key Files

| File | Purpose |
|---|---|
| `agent/triage.py` | Claude Sonnet integration — classifies alerts, proposes and dispatches remediation |
| `agent/k8s_client.py` | Kubernetes API wrapper — cordon, delete pod, patch deployment |
| `agent/claude_client.py` | Anthropic SDK wrapper — structured prompts, parsed responses |
| `agent/config.py` | Config loader — env vars + Azure Key Vault secrets |
| `k8s/falco-values.yaml` | Falco Helm values with custom warden rules |
| `k8s/opa-templates.yaml` | Rego constraint template definitions |
| `k8s/opa-constraints.yaml` | Constraint instances applied cluster-wide |
| `infra/main.tf` | AKS cluster + Key Vault Terraform resources |

---

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env  # fill in your values

# Run agent locally
python -m agent.main

# Run tests
pytest tests/ -v

# Terraform — plan only, NEVER apply without approval
cd infra && terraform init && terraform plan

# Apply k8s policies
kubectl apply -f k8s/opa-templates.yaml
kubectl apply -f k8s/opa-constraints.yaml
helm install falco falcosecurity/falco -f k8s/falco-values.yaml

# Test OPA enforcement
kubectl apply -f k8s/test-pod-bad.yaml   # should be blocked
kubectl apply -f k8s/test-pod-good.yaml  # should succeed
```

---

## Environment & Secrets

All secrets live in Azure Key Vault in production. See `.env.example` for local development. Never commit `.env` files or any credentials to git.

---

## Portfolio Context

This is a portfolio project for [adventuringghost.com](https://adventuringghost.com). Write-ups live in:
- `docs/case-study.md` — technical deep-dive: architecture decisions, threat model, rule design
- `docs/portfolio-post.md` — audience-facing summary for the portfolio site
