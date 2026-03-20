FROM eclipse-temurin:21-jdk AS builder
RUN apt-get update && apt-get install -y curl && \
    curl -fsSL https://scala.jfrog.io/artifactory/debian/sbt-1.10.0.deb -o sbt.deb && \
    dpkg -i sbt.deb && rm sbt.deb
WORKDIR /build
COPY build.sbt .
COPY project/ project/
COPY src/ src/
RUN sbt assembly

FROM eclipse-temurin:21-jre
ADD https://github.com/open-telemetry/opentelemetry-java-instrumentation/releases/latest/download/opentelemetry-javaagent.jar \
    /otel/opentelemetry-javaagent.jar
WORKDIR /app
COPY --from=builder /build/target/scala-3.3.3/notification-service-assembly-0.1.0.jar app.jar
ENTRYPOINT ["java", "-javaagent:/otel/opentelemetry-javaagent.jar", "-Xmx512m", "-jar", "app.jar"]
