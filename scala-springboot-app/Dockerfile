# ---- Stage 1: Build ----
# Spring Boot 4.0 requires Java 21 minimum (Spring Framework 7.0 requirement)
FROM eclipse-temurin:21-jdk AS builder

# Install sbt
RUN apt-get update && apt-get install -y curl && \
    curl -fsSL https://scala.jfrog.io/artifactory/debian/sbt-1.10.0.deb -o sbt.deb && \
    dpkg -i sbt.deb && rm sbt.deb

WORKDIR /build
COPY build.sbt .
COPY project/ project/
COPY src/ src/

# Build fat jar
RUN sbt assembly

# ---- Stage 2: Runtime ----
# Java 21 LTS — required by Spring Boot 4.0 / Spring Framework 7.0
FROM eclipse-temurin:21-jre

# OTel Java agent — still useful alongside spring-boot-starter-opentelemetry
# The starter configures the SDK; the agent adds deep auto-instrumentation for:
#   JDBC queries, HTTP clients, Redis commands, Kafka, gRPC etc.
# Together they give complete coverage with zero extra code.
ADD https://github.com/open-telemetry/opentelemetry-java-instrumentation/releases/latest/download/opentelemetry-javaagent.jar \
    /otel/opentelemetry-javaagent.jar

WORKDIR /app
COPY --from=builder /build/target/scala-3.3.3/scala-springboot-demo-assembly-0.1.0.jar app.jar

# All OTel config injected via env vars in K8s Deployment — nothing hardcoded here
ENTRYPOINT ["java", \
  "-javaagent:/otel/opentelemetry-javaagent.jar", \
  "-Xmx512m", \
  "-jar", "app.jar"]
