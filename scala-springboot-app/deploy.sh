#!/usr/bin/env zsh
# =============================================================================
# Build and deploy the Scala Spring Boot app into minikube
# Run each section manually
# =============================================================================

# =============================================================================
# STEP 1 — Point Docker to minikube's internal registry
# This means the image you build is immediately available inside minikube
# without pushing to DockerHub or a registry
# =============================================================================
eval $(minikube docker-env)

# Verify you're now building inside minikube
docker info | grep "Name"
# Should show: Name: minikube


# =============================================================================
# STEP 2 — Build the Docker image inside minikube
# =============================================================================
cd "$(dirname "$0")"

docker build -t scala-springboot-demo:latest .

# Verify the image is available inside minikube
docker images | grep scala-springboot-demo


# =============================================================================
# STEP 3 — Deploy to Kubernetes
# =============================================================================
kubectl apply -f k8s/deployment.yaml

# Watch the pod come up (takes ~30s for Spring Boot to start)
kubectl get pods -l app=scala-springboot-demo -w


# =============================================================================
# STEP 4 — Verify it's running
# =============================================================================

# Check logs — look for "Started DemoApplication"
kubectl logs -l app=scala-springboot-demo --tail=30

# Check that OTel agent loaded (look for "opentelemetry" in startup logs)
kubectl logs -l app=scala-springboot-demo | grep -i "opentelemetry\|otel"


# =============================================================================
# STEP 5 — Test the API
# =============================================================================

# Port-forward so you can hit the API locally
kubectl port-forward svc/scala-springboot-demo 9090:8080 &

# Wait a moment then test:
sleep 3

# Place an order (creates a trace: HTTP span → place-order span → SQL INSERT span)
curl -s -X POST http://localhost:9090/api/orders \
  -H "Content-Type: application/json" \
  -d '{"productId": "widget-123", "quantity": 5}' | python3 -m json.tool

# Get orders (creates a trace: HTTP span → get-orders-by-status span → SQL SELECT span)
curl -s http://localhost:9090/api/orders?status=PENDING | python3 -m json.tool

# Health check
curl -s http://localhost:9090/actuator/health | python3 -m json.tool


# =============================================================================
# STEP 6 — Verify data in Splunk Observability
# =============================================================================
# APM: https://app.signalfx.com/#/apm
#   - Environment: dev
#   - Service: scala-springboot-demo
#   - You should see:
#     * HTTP spans (POST /api/orders, GET /api/orders)
#     * Child spans (place-order, get-orders-by-status)
#     * DB spans (sql SELECT, sql INSERT from JPA)
#     * JVM metrics in the Runtime tab

# K8s Navigator: https://app.signalfx.com/#/navigator/Kubernetes%20pods
#   - Filter cluster: otel-demo-local
#   - Pod: scala-springboot-demo-xxx


# =============================================================================
# CLEANUP
# =============================================================================
# kubectl delete -f k8s/deployment.yaml
# kill %1  # stop port-forward
