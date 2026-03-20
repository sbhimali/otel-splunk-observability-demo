from fpdf import FPDF
import re

BLUE  = (0,   82, 136)
LBLUE = (0,  113, 188)
GRAY  = (245, 245, 245)
DGRAY = (80,  80,  80)
BLACK = (30,  30,  30)
WHITE = (255, 255, 255)
GREEN = (0,  153,  76)

class PDF(FPDF):
    def header(self):
        self.set_fill_color(*BLUE)
        self.rect(0, 0, 210, 18, 'F')
        self.set_font('Helvetica', 'B', 11)
        self.set_text_color(*WHITE)
        self.set_xy(10, 4)
        self.cell(0, 10, 'Splunk Observability Cloud - OTel Instrumentation Guide', ln=False)
        self.ln(18)

    def footer(self):
        self.set_y(-12)
        self.set_font('Helvetica', '', 8)
        self.set_text_color(*DGRAY)
        self.cell(0, 8, f'Page {self.page_no()} | Splunk + OpenTelemetry Java Agent', align='C')

    def section_title(self, text, level=1):
        self.ln(4)
        if level == 1:
            self.set_fill_color(*BLUE)
            self.set_text_color(*WHITE)
            self.set_font('Helvetica', 'B', 13)
            self.cell(0, 9, f'  {text}', ln=True, fill=True)
        elif level == 2:
            self.set_fill_color(*LBLUE)
            self.set_text_color(*WHITE)
            self.set_font('Helvetica', 'B', 11)
            self.cell(0, 8, f'  {text}', ln=True, fill=True)
        else:
            self.set_text_color(*BLUE)
            self.set_font('Helvetica', 'B', 10)
            self.cell(0, 7, text, ln=True)
        self.set_text_color(*BLACK)
        self.ln(2)

    def body_text(self, text):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(*BLACK)
        self.multi_cell(0, 6, text)
        self.ln(1)

    def code_block(self, code):
        self.set_fill_color(*GRAY)
        self.set_draw_color(200, 200, 200)
        self.set_font('Courier', '', 8)
        self.set_text_color(40, 40, 40)
        lines = code.strip().split('\n')
        pad = 4
        self.set_x(10)
        self.cell(190, pad, '', ln=True, fill=True, border='TLR')
        for line in lines:
            self.set_x(10)
            safe = line.replace('\u2019', "'").replace('\u2018', "'").replace('\u2014', '-').replace('\u2013', '-').replace('\u2022', '*')
            safe = safe.encode('latin-1', 'replace').decode('latin-1')
            self.cell(190, 5, f'  {safe}', ln=True, fill=True, border='LR')
        self.set_x(10)
        self.cell(190, pad, '', ln=True, fill=True, border='BLR')
        self.ln(3)

    def table(self, headers, rows, col_widths=None):
        if col_widths is None:
            w = 190 // len(headers)
            col_widths = [w] * len(headers)
        # Header row
        self.set_fill_color(*BLUE)
        self.set_text_color(*WHITE)
        self.set_font('Helvetica', 'B', 9)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, f'  {h}', border=1, fill=True)
        self.ln()
        # Data rows
        self.set_text_color(*BLACK)
        self.set_font('Helvetica', '', 9)
        for ri, row in enumerate(rows):
            self.set_fill_color(250, 250, 250) if ri % 2 == 0 else self.set_fill_color(*WHITE)
            for i, cell in enumerate(row):
                safe = str(cell).encode('latin-1', 'replace').decode('latin-1')
                self.cell(col_widths[i], 6, f'  {safe}', border=1, fill=True)
            self.ln()
        self.ln(3)

    def bullet(self, text, indent=5):
        self.set_font('Helvetica', '', 10)
        self.set_text_color(*BLACK)
        x = self.get_x() + indent
        self.set_x(x)
        safe = text.encode('latin-1', 'replace').decode('latin-1')
        self.multi_cell(0, 6, f'\u2022  {safe}')

    def note_box(self, text, color=GREEN):
        self.set_fill_color(*color)
        self.set_text_color(*WHITE)
        self.set_font('Helvetica', 'B', 9)
        self.cell(0, 7, f'  {text}', ln=True, fill=True)
        self.set_text_color(*BLACK)
        self.ln(1)


pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=18)
pdf.add_page()

# ── TITLE PAGE ────────────────────────────────────────────────────────────────
pdf.set_fill_color(*BLUE)
pdf.rect(0, 18, 210, 50, 'F')
pdf.set_xy(0, 28)
pdf.set_font('Helvetica', 'B', 22)
pdf.set_text_color(*WHITE)
pdf.cell(0, 12, 'Instrumenting Java/Scala Apps', align='C', ln=True)
pdf.set_font('Helvetica', 'B', 16)
pdf.cell(0, 10, 'with OpenTelemetry Contrib Agent', align='C', ln=True)
pdf.set_font('Helvetica', '', 11)
pdf.cell(0, 8, 'Sending Traces & Metrics to Splunk Observability Cloud', align='C', ln=True)
pdf.set_xy(0, 72)
pdf.set_font('Helvetica', 'B', 10)
pdf.set_text_color(*GRAY)
pdf.cell(0, 6, 'Zero application code changes required', align='C', ln=True)
pdf.set_text_color(*BLACK)
pdf.ln(20)

# ── OVERVIEW ──────────────────────────────────────────────────────────────────
pdf.section_title('Overview')
pdf.body_text(
    'This guide explains how to instrument any JVM-based application (Java, Scala, Kotlin) '
    'running on Kubernetes using the OpenTelemetry Java Agent and route telemetry to '
    'Splunk Observability Cloud via the OTel Contrib Collector.\n\n'
    'The approach uses automatic bytecode instrumentation - the agent attaches to the JVM at '
    'startup and instruments all supported libraries without any changes to your application code.'
)

pdf.note_box('Zero application code changes required')

# ── WHAT YOU GET ──────────────────────────────────────────────────────────────
pdf.section_title('What You Get Automatically')
pdf.table(
    ['Signal', 'Examples'],
    [
        ['Distributed Traces', 'Every HTTP request, outbound call, DB query - full trace chains'],
        ['Service Map', 'Auto-discovered dependency graph across all services'],
        ['DB Spans', 'SQL queries with table names, durations, and error details'],
        ['JVM Metrics', 'Heap usage, GC pauses, thread count, connection pool'],
        ['K8s Metrics', 'Pod CPU/memory, node health, deployment status'],
        ['HTTP Metrics', 'Request rate, latency percentiles, error rate per endpoint'],
    ],
    [50, 140]
)

# ── ARCHITECTURE ──────────────────────────────────────────────────────────────
pdf.section_title('Architecture')
pdf.code_block(
'''Your Application Pod
  JVM + OTel Java Agent (attached at startup)
    Auto-instruments: HTTP, JDBC, HTTP clients, JVM metrics
         |
         | OTLP gRPC (port 4317)
         v
OTel Contrib Collector (DaemonSet - one per node)
  Receives OTLP traces & metrics
  Enriches with K8s pod/node/namespace metadata
  Forwards to Splunk Observability Cloud
         |
         | HTTPS (SignalFx/SAPM exporters)
         v
Splunk Observability Cloud
  APM (traces & service map)
  Infrastructure (K8s Navigator)'''
)

# ── STEP 1 ────────────────────────────────────────────────────────────────────
pdf.add_page()
pdf.section_title('Step 1 - Deploy the OTel Contrib Collector')
pdf.body_text(
    'The collector runs as a DaemonSet (one pod per Kubernetes node). It receives telemetry '
    'from your application and forwards it to Splunk Observability Cloud. A separate Cluster '
    'Receiver deployment collects Kubernetes infrastructure metrics.'
)

pdf.section_title('1a. Create credentials secret', level=3)
pdf.code_block(
'''kubectl create secret generic otel-contrib-collector \\
  --from-literal=splunk_observability_access_token=<YOUR_INGEST_TOKEN> \\
  --from-literal=splunk_observability_realm=<YOUR_REALM>

# Realm examples: us0, us1, us2, eu0, ap0'''
)

pdf.section_title('1b. Apply collector manifests', level=3)
pdf.code_block(
'''# Apply all collector manifests at once
kubectl apply -f k8s_manifests/

# Manifests include:
#   configmap-agent.yaml             - pipeline config (receivers/processors/exporters)
#   daemonset.yaml                   - one collector per node
#   deployment-cluster-receiver.yaml - K8s infrastructure metrics
#   clusterRole.yaml                 - RBAC permissions to read pod/node metadata
#   serviceAccount.yaml              - service identity for the collector'''
)

pdf.section_title('1c. Verify collector is running', level=3)
pdf.code_block(
'''kubectl get pods -l app=otel-collector

# Expected output:
# NAME                                               READY   STATUS
# otel-contrib-collector-agent-xxxxx                 1/1     Running
# otel-contrib-collector-k8s-cluster-receiver-xxxxx  1/1     Running'''
)

# ── STEP 2 ────────────────────────────────────────────────────────────────────
pdf.section_title('Step 2 - Add the OTel Java Agent to Your Container')
pdf.body_text(
    'The OTel Java Agent is a single JAR file downloaded into your container image. '
    'It attaches to the JVM via a standard -javaagent flag. No code changes, no new '
    'dependencies in your build file.'
)

pdf.section_title('Dockerfile changes', level=3)
pdf.code_block(
'''FROM eclipse-temurin:21-jre   # or any JRE/JDK base image

# 1. Download the agent - pin a version in production
ADD https://github.com/open-telemetry/opentelemetry-java-instrumentation/\\
releases/download/v2.26.0/opentelemetry-javaagent.jar /otel/opentelemetry-javaagent.jar

COPY target/your-app.jar app.jar

# 2. Attach the agent via -javaagent JVM argument
ENTRYPOINT ["java", "-javaagent:/otel/opentelemetry-javaagent.jar", "-jar", "app.jar"]'''
)

pdf.body_text('If you use a startup script or set JAVA_TOOL_OPTIONS:')
pdf.code_block(
'''# Alternative: use JAVA_TOOL_OPTIONS env var (works without touching Dockerfile ENTRYPOINT)
ENV JAVA_TOOL_OPTIONS="-javaagent:/otel/opentelemetry-javaagent.jar"'''
)

# ── STEP 3 ────────────────────────────────────────────────────────────────────
pdf.add_page()
pdf.section_title('Step 3 - Configure via Kubernetes Environment Variables')
pdf.body_text(
    'All OTel Java Agent configuration is done through environment variables in your '
    'Kubernetes Deployment manifest. No config files, no code changes.'
)

pdf.code_block(
'''spec:
  containers:
    - name: your-app
      image: your-app:latest
      env:
        # --- REQUIRED: Get the node IP to reach the DaemonSet collector ---
        - name: K8S_NODE_IP
          valueFrom:
            fieldRef:
              fieldPath: status.hostIP   # Kubernetes downward API

        # --- Service name shown in Splunk APM service map ---
        - name: OTEL_SERVICE_NAME
          value: "payment-service"       # Use your service name

        # --- Send OTLP to the collector on the same node ---
        - name: OTEL_EXPORTER_OTLP_ENDPOINT
          value: "http://$(K8S_NODE_IP):4317"

        - name: OTEL_EXPORTER_OTLP_PROTOCOL
          value: "grpc"

        # --- Resource attributes: tag all spans and metrics ---
        - name: OTEL_RESOURCE_ATTRIBUTES
          value: "deployment.environment=production,service.version=1.0.0"

        # --- Trace context propagation formats ---
        - name: OTEL_PROPAGATORS
          value: "tracecontext,baggage,b3multi"

        # --- Disable log export if no logs pipeline in collector ---
        - name: OTEL_LOGS_EXPORTER
          value: "none"'''
)

pdf.section_title('Environment Variables Reference', level=3)
pdf.table(
    ['Variable', 'Description', 'Example Value'],
    [
        ['OTEL_SERVICE_NAME', 'Service name in APM', 'payment-service'],
        ['OTEL_EXPORTER_OTLP_ENDPOINT', 'Collector endpoint', 'http://$(K8S_NODE_IP):4317'],
        ['OTEL_EXPORTER_OTLP_PROTOCOL', 'Transport protocol', 'grpc'],
        ['OTEL_RESOURCE_ATTRIBUTES', 'Extra tags on all spans', 'deployment.environment=prod'],
        ['OTEL_PROPAGATORS', 'Trace context formats', 'tracecontext,baggage,b3multi'],
        ['OTEL_TRACES_SAMPLER', 'Sampling strategy', 'parentbased_always_on'],
        ['OTEL_LOGS_EXPORTER', 'Log export toggle', 'none (disable) or otlp'],
    ],
    [70, 65, 55]
)

# ── STEP 4 ────────────────────────────────────────────────────────────────────
pdf.section_title('Step 4 - Deploy and Verify')

pdf.section_title('4a. Deploy your application', level=3)
pdf.code_block(
'''kubectl apply -f k8s/deployment.yaml
kubectl rollout status deployment/your-app'''
)

pdf.section_title('4b. Verify the agent loaded successfully', level=3)
pdf.code_block(
'''kubectl logs deployment/your-app | head -3

# Expected first line:
# [otel.javaagent] INFO io.opentelemetry.javaagent.tooling.VersionLogger
#   - opentelemetry-javaagent - version: 2.26.0'''
)

pdf.section_title('4c. Check Splunk Observability Cloud', level=3)
pdf.body_text(
    'Within 1-2 minutes of your first requests, you should see:\n'
    '  1. APM > Services: your service appears with latency/rate/error charts\n'
    '  2. APM > Service Map: dependency graph with call rates\n'
    '  3. APM > Traces: drill into individual traces with full span waterfall\n'
    '  4. Infrastructure > Kubernetes: pod and node metrics appear'
)

# ── MULTI SERVICE ─────────────────────────────────────────────────────────────
pdf.add_page()
pdf.section_title('Multi-Service Distributed Tracing')
pdf.body_text(
    'When multiple services are all instrumented with the Java Agent, trace context is '
    'automatically propagated on all outbound HTTP calls. You see a single trace '
    'spanning all services - no code changes needed.'
)

pdf.section_title('How it works', level=3)
pdf.body_text('The agent intercepts all outbound HTTP calls and injects W3C traceparent headers. The receiving service reads those headers and continues the same trace.')
pdf.code_block(
'''POST /api/orders  [order-service]          traceId: abc123  <-- trace starts here
  |
  +-- GET /api/inventory/laptop  [inventory-service]   traceId: abc123 (same trace)
  |     +-- SELECT * FROM products WHERE...            traceId: abc123
  |
  +-- INSERT INTO orders...                            traceId: abc123
  |
  +-- POST /api/notifications  [notification-service]  traceId: abc123 (same trace)
        +-- INSERT INTO notifications...               traceId: abc123

Result in Splunk APM: one trace with 6 spans across 3 services'''
)

pdf.body_text('Supported HTTP clients for automatic propagation:')
pdf.table(
    ['Client Library', 'Auto-Instrumented'],
    [
        ['Spring RestTemplate / WebClient', 'Yes'],
        ['OkHttp 3.x / 4.x', 'Yes'],
        ['Apache HttpClient 4.x / 5.x', 'Yes'],
        ['java.net.HttpURLConnection', 'Yes'],
        ['Feign / OpenFeign', 'Yes'],
        ['gRPC stub calls', 'Yes'],
    ],
    [100, 90]
)

# ── FRAMEWORKS ────────────────────────────────────────────────────────────────
pdf.section_title('Auto-Instrumented Frameworks (100+ libraries)')
pdf.table(
    ['Category', 'Libraries'],
    [
        ['Web Frameworks', 'Spring MVC, Spring WebFlux, JAX-RS, Servlet, Quarkus, Micronaut'],
        ['Databases', 'JDBC (all drivers), Hibernate, JPA, MyBatis, R2DBC, MongoDB'],
        ['Caching', 'Redis (Jedis/Lettuce), Memcached, Ehcache'],
        ['Messaging', 'Kafka, RabbitMQ, JMS, ActiveMQ, AWS SQS, Azure Service Bus'],
        ['AWS SDK', 'S3, DynamoDB, SQS, SNS, Lambda, Kinesis'],
        ['JVM Metrics', 'Heap, GC, threads, class loading, connection pools'],
    ],
    [40, 150]
)

# ── TROUBLESHOOTING ───────────────────────────────────────────────────────────
pdf.section_title('Troubleshooting')
pdf.table(
    ['Symptom', 'Solution'],
    [
        ['No service in APM after 2 minutes', 'Check pod logs for "opentelemetry-javaagent version:" line'],
        ['Agent line not in logs', '-javaagent flag missing in ENTRYPOINT or JAVA_TOOL_OPTIONS'],
        ['Connection refused to collector', 'Verify K8S_NODE_IP resolves - check DaemonSet is running on node'],
        ['401 Unauthorized in collector logs', 'Splunk token is invalid or lacks Ingest permissions'],
        ['Traces missing K8s attributes', 'Collector ClusterRole missing pod/node list permissions'],
        ['Only one service appears in map', 'Ensure ALL services have unique OTEL_SERVICE_NAME set'],
        ['TLS cert errors (dev/minikube)', 'Set OTEL_EXPORTER_OTLP_INSECURE=true (dev only)'],
        ['High trace volume / cost', 'Set OTEL_TRACES_SAMPLER=traceidratio;OTEL_TRACES_SAMPLER_ARG=0.1'],
    ],
    [80, 110]
)

# ── SUMMARY ───────────────────────────────────────────────────────────────────
pdf.add_page()
pdf.section_title('Summary - What to Do')
pdf.table(
    ['Step', 'Action', 'Where'],
    [
        ['1', 'Create K8s secret with Splunk access token + realm', 'Kubernetes'],
        ['2', 'Apply OTel Contrib Collector DaemonSet manifests', 'Kubernetes'],
        ['3', 'Add ADD + download of opentelemetry-javaagent.jar', 'Dockerfile'],
        ['4', 'Add -javaagent:/otel/opentelemetry-javaagent.jar to JVM args', 'Dockerfile'],
        ['5', 'Add OTEL_SERVICE_NAME env var', 'K8s Deployment'],
        ['6', 'Add OTEL_EXPORTER_OTLP_ENDPOINT=http://$(K8S_NODE_IP):4317', 'K8s Deployment'],
        ['7', 'Add OTEL_RESOURCE_ATTRIBUTES with environment/version', 'K8s Deployment'],
        ['8', 'Deploy and check APM in Splunk Observability Cloud', 'Splunk UI'],
    ],
    [12, 110, 68]
)

pdf.ln(4)
pdf.note_box('Total changes to your application code: ZERO', color=GREEN)
pdf.ln(4)

pdf.body_text(
    'The OTel Java Agent instruments your application entirely at the JVM level using '
    'bytecode manipulation. Your source code, build scripts, and dependencies remain '
    'completely unchanged. Only your Dockerfile and Kubernetes Deployment YAML are updated.'
)

pdf.ln(6)
pdf.set_fill_color(*BLUE)
pdf.rect(10, pdf.get_y(), 190, 24, 'F')
pdf.set_xy(10, pdf.get_y() + 4)
pdf.set_font('Helvetica', 'B', 11)
pdf.set_text_color(*WHITE)
pdf.cell(190, 8, '  References', ln=True)
pdf.set_font('Helvetica', '', 9)
pdf.cell(190, 6, '  OTel Java Agent: github.com/open-telemetry/opentelemetry-java-instrumentation', ln=True)
pdf.cell(190, 6, '  Splunk Observability: docs.splunk.com/observability', ln=True)

path = '/Users/sbhimali/Library/CloudStorage/OneDrive-Cisco/Documents/Cursor/Otel/Instrumentation-Guide.pdf'
pdf.output(path)
print(f'PDF saved to: {path}')
