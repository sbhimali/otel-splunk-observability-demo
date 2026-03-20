# Instrumenting a Java/Scala Application with OpenTelemetry Contrib Agent
## Sending Traces & Metrics to Splunk Observability Cloud

---

## Overview

This guide explains how to instrument any **JVM-based application** (Java, Scala, Kotlin) running on Kubernetes using the **OpenTelemetry Java Agent** and route telemetry to **Splunk Observability Cloud** via the **OTel Contrib Collector**.

**Zero application code changes are required.**

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│                  Kubernetes Node                │
│                                                 │
│  ┌──────────────────────────────────────────┐   │
│  │  Your Application Pod                    │   │
│  │  ┌────────────────────────────────────┐  │   │
│  │  │  JVM + OTel Java Agent (JAR)       │  │   │
│  │  │  Auto-instruments:                 │  │   │
│  │  │  • HTTP endpoints (Spring MVC etc) │  │   │
│  │  │  • JDBC / SQL queries              │  │   │
│  │  │  • HTTP client calls               │  │   │
│  │  │  • JVM runtime metrics             │  │   │
│  │  └──────────────┬─────────────────────┘  │   │
│  └─────────────────┼────────────────────────┘   │
│                    │ OTLP gRPC (port 4317)       │
│  ┌─────────────────▼────────────────────────┐   │
│  │  OTel Contrib Collector (DaemonSet)      │   │
│  │  • Receives OTLP traces & metrics        │   │
│  │  • Enriches with K8s pod/node metadata   │   │
│  │  • Forwards to Splunk Observability      │   │
│  └──────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
                         │
                         │ HTTPS (SignalFx exporter)
                         ▼
          ┌──────────────────────────┐
          │  Splunk Observability    │
          │  • APM (traces)          │
          │  • Infrastructure        │
          │    (K8s metrics)         │
          └──────────────────────────┘
```

---

## What You Get — Without Touching Your Code

| Signal | Examples |
|---|---|
| **Traces** | Every HTTP request, DB query, and outbound HTTP call — automatically |
| **Service Map** | Dependency graph across all services |
| **DB Spans** | SQL queries with table names and durations |
| **JVM Metrics** | Heap, GC, threads, connection pool usage |
| **K8s Metrics** | Pod CPU/memory, node health, deployment status |
| **Distributed Traces** | Cross-service trace context propagated automatically |

---

## Step 1 — Deploy the OTel Contrib Collector

The collector runs as a **DaemonSet** (one per node) and a **Cluster Receiver** (one per cluster).

### 1a. Create a namespace and credentials secret

```bash
kubectl create secret generic otel-contrib-collector \
  --from-literal=splunk_observability_access_token=<YOUR_TOKEN> \
  --from-literal=splunk_observability_realm=<YOUR_REALM>
```

Replace:
- `<YOUR_TOKEN>` — your Splunk Observability **Ingest** access token
- `<YOUR_REALM>` — e.g. `us1`, `eu0`, `us2`

### 1b. Apply the collector manifests

```bash
kubectl apply -f k8s_manifests/
```

The manifests include:
- `configmap-agent.yaml` — collector pipeline config (receivers, processors, exporters)
- `daemonset.yaml` — one collector agent pod per node
- `deployment-cluster-receiver.yaml` — cluster-wide K8s metrics
- `clusterRole.yaml` + `clusterRoleBinding.yaml` + `serviceAccount.yaml` — RBAC

### 1c. Verify the collector is running

```bash
kubectl get pods -l app=otel-collector
# Expected:
# otel-contrib-collector-agent-xxxxx          1/1  Running
# otel-contrib-collector-k8s-cluster-receiver  1/1  Running
```

---

## Step 2 — Add the OTel Java Agent to Your Container

The agent is a single JAR that attaches to the JVM at startup. **No code changes needed.**

### 2a. Download the agent in your Dockerfile

```dockerfile
FROM eclipse-temurin:21-jre

# Download the OTel Java Agent
ADD https://github.com/open-telemetry/opentelemetry-java-instrumentation/releases/latest/download/opentelemetry-javaagent.jar \
    /otel/opentelemetry-javaagent.jar

COPY target/your-app.jar app.jar

# Attach the agent via -javaagent JVM flag
ENTRYPOINT ["java", "-javaagent:/otel/opentelemetry-javaagent.jar", "-jar", "app.jar"]
```

> **Tip:** Pin a specific agent version instead of `latest` in production:
> ```
> .../releases/download/v2.26.0/opentelemetry-javaagent.jar
> ```

---

## Step 3 — Configure the Agent via Environment Variables

Add these environment variables to your **Kubernetes Deployment**. No restart of the collector is needed.

```yaml
spec:
  containers:
    - name: your-app
      image: your-app:latest
      env:
        # --- Required: Node IP to reach the DaemonSet collector on the same node ---
        - name: K8S_NODE_IP
          valueFrom:
            fieldRef:
              fieldPath: status.hostIP

        # --- Service identity (appears in Splunk APM service map) ---
        - name: OTEL_SERVICE_NAME
          value: "your-service-name"

        # --- Send OTLP to the collector DaemonSet on this node ---
        - name: OTEL_EXPORTER_OTLP_ENDPOINT
          value: "http://$(K8S_NODE_IP):4317"

        - name: OTEL_EXPORTER_OTLP_PROTOCOL
          value: "grpc"

        # --- Resource attributes (tag every span/metric) ---
        - name: OTEL_RESOURCE_ATTRIBUTES
          value: "deployment.environment=production,service.version=1.0.0"

        # --- Trace context propagation (W3C + B3 for legacy systems) ---
        - name: OTEL_PROPAGATORS
          value: "tracecontext,baggage,b3multi"

        # --- Disable log export if collector has no logs pipeline ---
        - name: OTEL_LOGS_EXPORTER
          value: "none"
```

### Key Environment Variables Reference

| Variable | Description | Example |
|---|---|---|
| `OTEL_SERVICE_NAME` | Service name in APM | `payment-service` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Collector gRPC endpoint | `http://$(K8S_NODE_IP):4317` |
| `OTEL_EXPORTER_OTLP_PROTOCOL` | Transport protocol | `grpc` or `http/protobuf` |
| `OTEL_RESOURCE_ATTRIBUTES` | Extra tags on all spans | `deployment.environment=prod` |
| `OTEL_PROPAGATORS` | Trace context formats | `tracecontext,baggage,b3multi` |
| `OTEL_TRACES_SAMPLER` | Sampling strategy | `parentbased_always_on` (default) |
| `OTEL_LOGS_EXPORTER` | Log export | `none` (disable) or `otlp` |

---

## Step 4 — Deploy and Verify

### 4a. Deploy your application

```bash
kubectl apply -f k8s/deployment.yaml
kubectl rollout status deployment/your-app
```

### 4b. Verify the agent loaded

```bash
kubectl logs deployment/your-app | head -5
# Expected:
# [otel.javaagent] INFO ... opentelemetry-javaagent - version: 2.x.x
```

### 4c. Generate some traffic

```bash
# Port-forward locally
kubectl port-forward svc/your-app 8080:8080

# Hit an endpoint
curl http://localhost:8080/your/endpoint
```

### 4d. Check Splunk Observability Cloud

1. Go to **APM** → your service should appear within 1–2 minutes
2. Go to **Infrastructure** → **Kubernetes** → your cluster appears
3. Click a trace to see the full span waterfall

---

## What the Collector Does (Key Configuration)

The OTel Contrib Collector pipeline enriches every span and metric with Kubernetes metadata automatically:

```
Receivers:                    Processors:              Exporters:
─────────────────────────     ─────────────────────    ──────────────────────
otlp (from your app)    ───►  k8sattributes       ───► sapm (traces to Splunk)
kubeletstats (node)           (adds pod, namespace,     signalfx (metrics)
prometheus (K8s infra)         node, container info)
```

Every span automatically gets enriched with:
- `k8s.pod.name`, `k8s.namespace.name`
- `k8s.node.name`, `k8s.cluster.name`
- `container.image.name`, `container.id`

---

## Multi-Service Distributed Tracing

When multiple services are instrumented, the Java agent automatically propagates trace context on all outbound HTTP calls (RestTemplate, WebClient, OkHttp, Apache HttpClient, etc.).

**No code changes needed** — a trace started in service A automatically continues in service B:

```
POST /api/orders  [order-service]    traceId: abc123
  │
  ├── GET /api/inventory/laptop [inventory-service]   same traceId: abc123
  │     └── SELECT * FROM products...                 same traceId: abc123
  │
  └── POST /api/notifications  [notification-service]  same traceId: abc123
        └── INSERT INTO notifications...               same traceId: abc123
```

All appear as a single trace in Splunk APM.

---

## Frameworks Auto-Instrumented by the Java Agent

The agent supports 100+ libraries out of the box. Common ones:

| Category | Libraries |
|---|---|
| **Web frameworks** | Spring MVC, Spring WebFlux, JAX-RS, Servlet, Micronaut, Quarkus |
| **HTTP clients** | RestTemplate, WebClient, OkHttp, Apache HttpClient, Feign |
| **Databases** | JDBC (all drivers), Hibernate, JPA, R2DBC, MongoDB, Redis |
| **Messaging** | Kafka, RabbitMQ, JMS, AWS SQS |
| **gRPC** | gRPC client & server |
| **AWS SDK** | S3, DynamoDB, SQS, Lambda |
| **JVM metrics** | Heap, GC, threads, class loading |

---

## Troubleshooting

| Symptom | Check |
|---|---|
| No service in APM | `kubectl logs <pod>` — confirm `opentelemetry-javaagent version:` line |
| No traces after 2 mins | Verify `OTEL_EXPORTER_OTLP_ENDPOINT` — should be `http://<node-ip>:4317` |
| 401 Unauthorized in collector | Splunk access token is invalid or expired — check Ingest permissions |
| TLS certificate error | Add `OTEL_EXPORTER_OTLP_INSECURE=true` for internal/dev clusters |
| Collector agent crashlooping | Check collector configmap YAML for indentation errors |
| Only some services appear | Ensure all services have `OTEL_SERVICE_NAME` set differently |

---

## Summary

| Step | What you do |
|---|---|
| 1 | Deploy OTel Contrib Collector (DaemonSet + Cluster Receiver) with your Splunk token |
| 2 | Add `ADD opentelemetry-javaagent.jar` to your Dockerfile |
| 3 | Add `-javaagent:/otel/opentelemetry-javaagent.jar` to your JVM startup command |
| 4 | Add 5 env vars to your K8s Deployment (`OTEL_SERVICE_NAME`, `OTEL_EXPORTER_OTLP_ENDPOINT`, etc.) |
| 5 | Deploy and check Splunk APM |

**Total application code changes: zero.**

---

*Generated from a working demo using Spring Boot 4.0, Scala 3.3, Kubernetes (Minikube), and OTel Contrib Collector v0.147.0 → Splunk Observability Cloud.*
