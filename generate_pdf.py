import sys
sys.path.insert(0, '/tmp/pypkgs')

from fpdf import FPDF
from fpdf.enums import XPos, YPos
import os

OUTPUT = os.path.join(os.path.dirname(__file__), "OTel_Instrumentation_Summary.pdf")

FONT_REGULAR = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_BOLD    = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_ITALIC  = "/System/Library/Fonts/Supplemental/Arial Italic.ttf"
FONT_MONO    = "/System/Library/Fonts/Supplemental/Courier New.ttf"

class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("Arial",        "", FONT_REGULAR)
        self.add_font("Arial",        "B", FONT_BOLD)
        self.add_font("Arial",        "I", FONT_ITALIC)
        self.add_font("CourierNew",   "", "/System/Library/Fonts/Supplemental/Courier New.ttf")

    def header(self):
        self.set_fill_color(18, 98, 163)
        self.rect(0, 0, 210, 18, 'F')
        self.set_font("Arial", "B", 11)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 4)
        self.cell(0, 10, "OTel Instrumentation - Scala Spring Boot on Kubernetes -> Splunk Observability")
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-12)
        self.set_font("Arial", "I", 8)
        self.set_text_color(130, 130, 130)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def section_title(self, title):
        self.ln(4)
        self.set_fill_color(230, 240, 250)
        self.set_font("Arial", "B", 11)
        self.set_text_color(18, 98, 163)
        self.cell(0, 8, f"  {title}", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def body_text(self, text, indent=0):
        self.set_font("Arial", "", 10)
        self.set_x(10 + indent)
        self.multi_cell(0, 6, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def bullet(self, text, indent=6):
        self.set_font("Arial", "", 10)
        self.set_x(10 + indent)
        self.cell(5, 6, "*")
        self.multi_cell(0, 6, text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def code_block(self, lines):
        self.set_fill_color(245, 245, 245)
        self.set_font("CourierNew", "", 8.5)
        self.set_text_color(40, 40, 40)
        self.set_x(10)
        for line in lines:
            self.cell(0, 5.5, line, new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def two_col_row(self, left, right, header=False):
        if header:
            self.set_fill_color(18, 98, 163)
            self.set_text_color(255, 255, 255)
            self.set_font("Arial", "B", 9.5)
        else:
            self.set_fill_color(245, 248, 252)
            self.set_text_color(0, 0, 0)
            self.set_font("Arial", "", 9.5)
        self.set_x(10)
        self.cell(80, 6.5, f"  {left}", border=1, fill=True)
        self.cell(0, 6.5, f"  {right}", border=1, fill=True,
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)


pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()
pdf.ln(8)


# ── Overview ─────────────────────────────────────────────────────────────────
pdf.section_title("Overview")
pdf.body_text(
    "We use a two-layer OTel instrumentation approach for our Scala Spring Boot 4.0 app "
    "running on Kubernetes. Telemetry is forwarded through an OTel Contrib Collector "
    "DaemonSet to Splunk Observability Cloud."
)


# ── Layer 1 ───────────────────────────────────────────────────────────────────
pdf.section_title("Layer 1 — Java Agent  (Zero Code Change)")
pdf.body_text("Attached at JVM startup in the Dockerfile:")
pdf.code_block([
    'ENTRYPOINT ["java", "-javaagent:/otel/opentelemetry-javaagent.jar", "-jar", "app.jar"]',
])
pdf.body_text("Automatically instruments:")
pdf.two_col_row("What", "Span / Metric created", header=True)
rows = [
    ("Spring MVC HTTP request",     "POST /api/orders  (root span)"),
    ("JPA / Hibernate SQL",         "SELECT orders WHERE status=?  (DB span)"),
    ("Spring Data Redis",           "GET key, SET key  (cache span)"),
    ("RestTemplate / WebClient",    "Outbound HTTP calls to other services"),
    ("Kafka producer / consumer",   "Message publish / consume spans"),
    ("JVM runtime metrics",         "Heap, GC, threads, connection pool size"),
]
for l, r in rows:
    pdf.two_col_row(l, r)
pdf.ln(2)


# ── Layer 2a ──────────────────────────────────────────────────────────────────
pdf.section_title("Layer 2a — Spring Boot 4.0 Native OTel Starter")
pdf.body_text("Added as a Maven dependency in build.sbt:")
pdf.code_block([
    '"org.springframework.boot" % "spring-boot-starter-opentelemetry" % "4.0.4"',
])
pdf.body_text("What it adds on top of the Java agent:")
pdf.bullet("Configures the OTel SDK natively inside Spring's application context")
pdf.bullet("Injects trace_id + span_id into every log line automatically via MDC")
pdf.bullet("Wires Micrometer metrics through the OTel SDK pipeline")
pdf.bullet("Reads all config from standard OTEL_* environment variables")
pdf.bullet("New in Spring Boot 4.0 — not available in 3.x")


# ── Layer 2b ──────────────────────────────────────────────────────────────────
pdf.section_title("Layer 2b — Manual Spans with @WithSpan")
pdf.body_text(
    "For business logic that the agent cannot see, @WithSpan annotations create "
    "named child spans with typed attributes:"
)
pdf.code_block([
    "@WithSpan(\"place-order\")",
    "def placeOrder(",
    "  @SpanAttribute(\"order.product_id\") productId: String,",
    "  @SpanAttribute(\"order.quantity\")   quantity: Int",
    "): Order =",
    "  Span.current().setAttribute(\"order.source\", \"api\")",
    "  ...",
])


# ── Full Trace Example ────────────────────────────────────────────────────────
pdf.section_title("Full Trace — POST /api/orders")
pdf.code_block([
    "POST /api/orders          <- Java agent: root HTTP span",
    "  |",
    "  +-- place-order         <- @WithSpan: child span",
    "  |     attributes: order.product_id, order.quantity, order.id",
    "  |",
    "  +-- INSERT INTO orders  <- Java agent: DB span",
    "        attributes: db.statement, db.system=h2",
])


# ── Configuration ─────────────────────────────────────────────────────────────
pdf.section_title("Configuration — Where Each Setting Lives")
pdf.two_col_row("File / Resource", "What it controls", header=True)
cfg_rows = [
    ("Dockerfile",              "Attaches Java agent to JVM at startup"),
    ("build.sbt",               "Adds spring-boot-starter-opentelemetry"),
    ("application.properties",  "Sampling rate, tracing export, log pattern"),
    ("K8s Deployment env vars", "OTEL_SERVICE_NAME, endpoint, environment tag"),
]
for l, r in cfg_rows:
    pdf.two_col_row(l, r)
pdf.ln(2)
pdf.body_text(
    "All endpoint and credential configuration is injected via Kubernetes environment "
    "variables — nothing is hardcoded in the application."
)


# ── Data Flow ─────────────────────────────────────────────────────────────────
pdf.section_title("Data Flow to Splunk Observability")
pdf.code_block([
    "Scala Spring Boot App",
    "  | (OTLP gRPC -> node hostIP:4317)",
    "  v",
    "OTel Contrib DaemonSet Agent   <- one pod per K8s node",
    "  |  enriches with: k8s.pod.name, k8s.namespace.name,",
    "  |                 container.image, deployment.environment",
    "  |",
    "  +-- Traces  --> Splunk Observability APM",
    "  +-- Metrics --> Splunk Observability Infrastructure / K8s Navigator",
    "  +-- JVM     --> APM Service -> Runtime tab",
])


# ── What You See in Splunk ────────────────────────────────────────────────────
pdf.section_title("What You See in Splunk Observability")
pdf.bullet("APM → Service Map: scala-springboot-demo with DB and downstream dependencies")
pdf.bullet("APM → Traces: full distributed traces with DB Query Performance tab")
pdf.bullet("APM → Runtime tab: JVM heap, GC pause, thread count per service")
pdf.bullet("K8s Navigator: pod/container metrics correlated to APM traces")
pdf.bullet("Environment filter: 'dev'  |  Cluster: otel-demo-local")


# ── Stack Versions ────────────────────────────────────────────────────────────
pdf.section_title("Stack Versions")
pdf.two_col_row("Component", "Version", header=True)
stack = [
    ("Spring Boot",          "4.0.4"),
    ("Spring Framework",     "7.0"),
    ("Scala",                "3.3.3"),
    ("Java",                 "21 (Eclipse Temurin)"),
    ("OTel Java Agent",      "Latest (auto-downloaded in Dockerfile)"),
    ("OTel SDK (via Boot)",  "1.54.0"),
    ("OTel Contrib Collector", "0.147.0"),
]
for l, r in stack:
    pdf.two_col_row(l, r)


pdf.output(OUTPUT)
print(f"PDF saved: {OUTPUT}")
