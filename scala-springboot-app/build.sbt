ThisBuild / scalaVersion := "3.3.3"
ThisBuild / version      := "0.1.0"
ThisBuild / organization := "com.example"

// Spring Boot 4.0 BOM — manages all Spring dependency versions
val springBootVersion = "4.0.4"

lazy val root = (project in file("."))
  .settings(
    name := "scala-springboot-demo",

    // Required so Spring MVC can read @RequestParam/@PathVariable names from bytecode
    javacOptions ++= Seq("-parameters"),

    // Import Spring Boot BOM so we don't need to specify versions for Spring deps
    dependencyOverrides += "org.springframework.boot" % "spring-boot-dependencies" % springBootVersion,

    libraryDependencies ++= Seq(
      // Spring Boot 4.0 (requires Java 21, Spring Framework 7.0)
      "org.springframework.boot" % "spring-boot-starter-web"             % springBootVersion,
      "org.springframework.boot" % "spring-boot-starter-actuator"        % springBootVersion,
      "org.springframework.boot" % "spring-boot-starter-data-jpa"        % springBootVersion,

      // Database (H2 2.4 bundled with Boot 4)
      "com.h2database"           % "h2"                                  % "2.4.240",

      // Logging
      "ch.qos.logback"           % "logback-classic"                     % "1.5.18",

      // Test
      "org.springframework.boot" % "spring-boot-starter-test"            % springBootVersion % Test
    ),

    // Spring Boot fat jar — keep service loader and autoconfiguration files
    assembly / assemblyMergeStrategy := {
      case PathList("META-INF", "spring", xs @ _*)     => MergeStrategy.concat
      case PathList("META-INF", "services", xs @ _*)   => MergeStrategy.concat
      case PathList("META-INF", "spring.factories")    => MergeStrategy.concat
      case PathList("META-INF", "MANIFEST.MF")         => MergeStrategy.discard
      case PathList("META-INF", xs @ _*)               => MergeStrategy.discard
      case "application.properties"                    => MergeStrategy.concat
      case x                                           => MergeStrategy.first
    },
    assembly / mainClass := Some("com.example.demo.DemoApplication")
  )
