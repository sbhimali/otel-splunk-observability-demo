#!/usr/bin/env zsh
# =============================================================================
# OTel Astronomy Shop → Splunk Observability Setup Script
# Run each section manually (do NOT run the whole file at once)
# =============================================================================

# =============================================================================
# STEP 0 — PREREQUISITES (run once)
# =============================================================================

# Install tools via Homebrew
brew install minikube kubectl helm

# Verify versions
minikube version
kubectl version --client
helm version


# =============================================================================
# STEP 1 — FILL IN YOUR CREDENTIALS
# =============================================================================
# Before anything else, open this file and replace the placeholders:
#   k8s_manifests/configmap-and-secrets.yaml
#
# Replace:
#   YOUR_REALM        → your Splunk Observability realm (e.g. us1, eu0)
#   YOUR_ACCESS_TOKEN → your Splunk Observability access token
#
# Find your realm:       https://app.signalfx.com/#/myprofile
# Find your token:       https://app.signalfx.com/#/organization/current?selectedKeyValue=sf_section:accesstokens


# =============================================================================
# STEP 2 — START MINIKUBE
# =============================================================================

# Start with enough resources for the Astronomy Shop (~20 microservices)
minikube start \
  --cpus=4 \
  --memory=8192 \
  --driver=docker

# Verify the cluster is up
kubectl cluster-info
kubectl get nodes


# =============================================================================
# STEP 3 — DEPLOY THE OTEL CONTRIB COLLECTOR
# =============================================================================

# Apply all K8s manifests (RBAC, ServiceAccount, ConfigMaps, DaemonSet, Deployment)
kubectl apply -f k8s_manifests/

# Watch until both collector pods are Running
kubectl get pods -w

# You should see:
#   otel-contrib-collector-agent-xxxxx          1/1  Running  (DaemonSet — one per node)
#   otel-contrib-collector-k8s-cluster-receiver 1/1  Running  (Deployment — single pod)

# Check agent logs to confirm it's connecting to Splunk Observability
kubectl logs -l component=otel-collector-agent --tail=50

# Check cluster receiver logs
kubectl logs -l component=otel-k8s-cluster-receiver --tail=50


# =============================================================================
# STEP 4 — DEPLOY THE ASTRONOMY SHOP
# =============================================================================

# Add the OpenTelemetry Helm chart repository
helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts
helm repo update

# Deploy the Astronomy Shop with our custom values
helm install otelshop open-telemetry/opentelemetry-demo \
  --values opentelemetry-demo-values.yaml \
  --timeout 10m

# Watch all pods come up (this takes 3–5 minutes the first time)
kubectl get pods -w

# You should eventually see ~15–20 pods all in Running state


# =============================================================================
# STEP 5 — ACCESS THE SHOP
# =============================================================================

# In a SEPARATE terminal, run minikube tunnel to expose the LoadBalancer
minikube tunnel
# (keep this terminal open — it needs sudo and stays running)

# Back in this terminal, get the external IP of the frontend
kubectl get svc otelshop-frontendproxy

# Open the shop in your browser (use the EXTERNAL-IP from above)
# http://<EXTERNAL-IP>:8080

# Or use minikube service shortcut:
minikube service otelshop-frontendproxy


# =============================================================================
# STEP 6 — VERIFY DATA IN SPLUNK OBSERVABILITY
# =============================================================================

# 1. APM — Traces
#    https://app.signalfx.com/#/apm
#    Look for services like: frontend, cartservice, checkoutservice, etc.
#    Environment filter: "dev" (matches deployment_environment in configmap)

# 2. Infrastructure — Kubernetes Navigator
#    https://app.signalfx.com/#/navigator/Kubernetes%20pods
#    Filter by cluster: "otel-demo-local"

# 3. Metrics sidebar — confirm hostmetrics are flowing
#    Search for metric: cpu.utilization


# =============================================================================
# TROUBLESHOOTING
# =============================================================================

# Collector not starting? Check events:
kubectl describe pod -l component=otel-collector-agent

# No data in Splunk? Check for auth errors in agent logs:
kubectl logs -l component=otel-collector-agent | grep -i "error\|401\|403"

# Wrong realm or token? Update the secret and restart:
kubectl apply -f k8s_manifests/configmap-and-secrets.yaml
kubectl rollout restart daemonset/otel-contrib-collector-agent
kubectl rollout restart deployment/otel-contrib-collector-k8s-cluster-receiver

# Astronomy Shop pod stuck in Pending? Check resources:
kubectl describe pod <pod-name>
# If OOMKilled, increase minikube memory: minikube stop && minikube start --memory=10240

# Clean up everything:
helm uninstall otelshop
kubectl delete -f k8s_manifests/
minikube stop
