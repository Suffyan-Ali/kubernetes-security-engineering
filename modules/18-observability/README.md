# 18 · Monitoring, logging, SIEM, security metrics and alerting

**Level:** Advanced | **Suggested time:** 5 hours

## Concepts and subtopics

Security observability correlates API audit, Kubernetes Events, workload/app logs, runtime sensor, node logs, CNI flows, registry/CI and cloud identity audit. Metrics (Prometheus), dashboards (Grafana), logs (Loki/Elastic/OpenSearch, Fluent Bit, Vector), traces (OpenTelemetry) and SIEM (e.g. cloud-native or enterprise SOC platform) solve different problems. Alerting pipeline: collect, normalize, enrich namespace/workload/identity, detect, deduplicate, route, triage, contain, verify and learn. Kubernetes Events are ephemeral and not an audit log. Protect observability endpoints, authenticated access, TLS, secure storage, RBAC and log data minimization; metric labels should not expose secrets or unbounded cardinality. Monitor apiserver 401/403/5xx rates, unexpected binding changes, exec, admission rejections, resource exhaustion, node health, container restarts, failed image pulls, runtime sensor loss and collector errors. Define SLO, thresholds, baselines and escalation.

## Files in this module

- `prometheus-rule-reference.yaml` — open this file in the module folder; full contents are reproduced in the offline HTML guide.

## Practical lab: implement, execute and verify

Run from the repository root after the setup module. In each new shell, run `export PATH="$PWD/scripts:$HOME/.local/bin:$PATH"`. The included `k` wrapper targets only the disposable lab. Expected outcomes are acceptance criteria, not observed results. Stop on unexpected results and troubleshoot before proceeding.

Use native observations from the lab:
```bash
k get --raw='/readyz?verbose'
k get events -A --sort-by=.metadata.creationTimestamp | tail -20
k get pods -A -o wide
k get --raw='/metrics' | grep '^apiserver_request_total' | head -15
scripts/audit-summary ks-audit
```
Audit module may have been cleaned; prior records may still exist due retention. Only query approved metadata. Endpoint access normally restricted; never expose /metrics publicly. If metrics-server is absent, `k top nodes` can fail; it measures utilization via Metrics API, not a full security monitoring system. Optional separate observability install: select pinned kube-prometheus-stack chart, inspect values and rendered manifests for CRDs, RBAC, endpoints, resource footprint and secret storage; install using lab kubeconfig, restrict Grafana/Prometheus service to ClusterIP and port-forward on 127.0.0.1 only. Adapt supplied PrometheusRule and ensure labels match the Prometheus ruleSelector before deploying. Verify query data and fire a benign test alert only in designated lab namespace or staging.

## Controlled attack scenario, misconfiguration and remediation

Monitoring service exposed externally reveals topology and workload identifiers. Prevent with controlled auth, local port-forward and selective RBAC/network policy. Synthetic denied requests (module 17) can generate baseline signals. Avoid generating load or brute-force traffic. Test alert logic on a synthetic event file and audit summary rather than stress-testing the cluster.

## Troubleshooting

Missing metrics: check endpoint access, scrape target, ServiceMonitor selector and labels/TLS, receiver status. Missing rule: inspect PrometheusRule CRD and ruleSelector. High 403 rate is not inherently an attack; correlate actor, release and baseline. Check time synchronization, log lag, retention, duplicate events and sensor loss.

## Industry use case and production recommendations

Separate telemetry access from production administration; define detection coverage matrix, evidence retention, service owner escalation and alert tests. Centralize audit/runtime/network/registry/cloud signals, store sensitive data encrypted, and continuously monitor data collection health. Record false-positive and response SLOs.

## Interview and scenario-based Q&A

**Q1. Audit log vs Event?**  
Audit log records selected API operations; Events are short-lived controller/workload observations.

**Q2. Prometheus vs SIEM?**  
Prometheus collects time-series metrics; SIEM correlates security event streams for detection and investigation.

**Q3. Why is high 403 ratio ambiguous?**  
It can be misconfigured app, deployment, or malicious attempts; enrich with identity and intent.

**Q4. A dashboard suddenly shows zero events. Is system safe?**  
First check pipeline health, lag, scrape and sensor availability.

## Assignment and evidence

Build a detection matrix for denied API writes, risky admission requests, workload shell, node not ready, collector outage and RBAC changes, with query and response.

Document in `evidence/18-observability/` using `templates/lab-report.md`; record before/after, expected and actual outcomes, root cause, residual risk and redacted evidence. Do not save secrets or tokens.

## Cleanup / rollback

Keep the files and notes. Remove only lab-created resources if applicable; never apply this lesson to an existing workplace cluster.

## Further reading

- https://kubernetes.io/docs/reference/instrumentation/metrics/
- https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
- https://github.com/prometheus-operator/kube-prometheus
- https://opentelemetry.io/docs/
