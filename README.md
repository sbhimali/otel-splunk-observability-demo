# OTel Contrib → Splunk Observability Cloud Demo

A multi-service Spring Boot 4 / Scala 3 demo showing **zero-code-change instrumentation** using the OpenTelemetry Java Agent and the OTel Contrib Collector.

## Architecture

```
load-generator
    └─► order-service  (Spring Boot 4, Scala 3)
            ├─► inventory-service    (stock check & reservation)
            └─► notification-service (EMAIL/SMS simulation)

All services → OTel Java Agent → OTel Contrib Collector DaemonSet → Splunk Observability Cloud
```

## Services

| Service | Port | Description |
|---|---|---|
| `order-service` (`scala-springboot-app/`) | 8080 | Creates/fulfils/cancels orders |
| `inventory-service` | 8080 | Product catalogue, stock management |
| `notification-service` | 8080 | Records EMAIL/SMS notifications |

## Instrumentation Approach

**Zero application code changes.** The OTel Java Agent attaches at JVM startup and auto-instruments:
- Spring MVC HTTP endpoints → request spans
- RestTemplate outbound calls → HTTP client spans + trace context propagation
- JDBC/Hibernate → SQL spans
- JVM → heap, GC, thread metrics

## Prerequisites

- Docker Desktop
- Minikube
- kubectl
- Helm

## Quick Start

```bash
# 1. Start cluster
minikube start --profile scala-demo --cpus=2 --memory=4096 --driver=docker

# 2. Set kubectl context
kubectl config use-context scala-demo

# 3. Create Splunk credentials secret
kubectl create secret generic otel-contrib-collector \
  --from-literal=splunk_observability_access_token=<YOUR_TOKEN> \
  --from-literal=splunk_observability_realm=<YOUR_REALM>

# 4. Deploy OTel Contrib Collector
kubectl apply -f k8s_manifests/

# 5. Build and deploy all services
eval $(minikube docker-env --profile scala-demo)
docker build -t scala-springboot-demo:latest scala-springboot-app/
docker build -t inventory-service:latest inventory-service/
docker build -t notification-service:latest notification-service/

kubectl apply -f scala-springboot-app/k8s/deployment.yaml
kubectl apply -f inventory-service/k8s/deployment.yaml
kubectl apply -f notification-service/k8s/deployment.yaml

# 6. Verify all pods are running
kubectl get pods

# 7. Generate load
kubectl port-forward svc/scala-springboot-demo 8081:8080 &
./load_gen.sh
```

## Key Files

| File/Directory | Purpose |
|---|---|
| `k8s_manifests/` | OTel Contrib Collector DaemonSet + Cluster Receiver |
| `scala-springboot-app/` | order-service source + K8s manifests |
| `inventory-service/` | inventory-service source + K8s manifests |
| `notification-service/` | notification-service source + K8s manifests |
| `Instrumentation-Guide.md` | Step-by-step customer guide |
| `Instrumentation-Guide.pdf` | PDF version of the guide |

## What You See in Splunk APM

- **Service Map** — 3 connected services with live call rates
- **Distributed Traces** — single trace spanning all 3 services with SQL spans
- **K8s Navigator** — pod/node metrics from the `scala-demo` cluster
- **Tag Spotlight** — filter by `deployment.environment`, `service.version`, etc.

## References

- [OpenTelemetry Java Instrumentation](https://github.com/open-telemetry/opentelemetry-java-instrumentation)
- [Splunk Observability Docs](https://docs.splunk.com/observability)
- [OTel Contrib Collector](https://github.com/open-telemetry/opentelemetry-collector-contrib)
