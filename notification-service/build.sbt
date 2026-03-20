ThisBuild / scalaVersion := "3.3.3"
ThisBuild / version      := "0.1.0"
ThisBuild / organization := "com.example"

val springBootVersion = "4.0.4"

lazy val root = (project in file("."))
  .settings(
    name := "notification-service",

    javacOptions ++= Seq("-parameters"),

    dependencyOverrides += "org.springframework.boot" % "spring-boot-dependencies" % springBootVersion,

    libraryDependencies ++= Seq(
      "org.springframework.boot" % "spring-boot-starter-web"        % springBootVersion,
      "org.springframework.boot" % "spring-boot-starter-actuator"   % springBootVersion,
      "org.springframework.boot" % "spring-boot-starter-data-jpa"   % springBootVersion,
      "com.h2database"           % "h2"                             % "2.4.240",
      "ch.qos.logback"           % "logback-classic"                % "1.5.18",
      "org.springframework.boot" % "spring-boot-starter-test"       % springBootVersion % Test
    ),

    assembly / assemblyMergeStrategy := {
      case PathList("META-INF", "spring", xs @ _*)   => MergeStrategy.concat
      case PathList("META-INF", "services", xs @ _*) => MergeStrategy.concat
      case PathList("META-INF", "spring.factories")  => MergeStrategy.concat
      case PathList("META-INF", "MANIFEST.MF")       => MergeStrategy.discard
      case PathList("META-INF", xs @ _*)             => MergeStrategy.discard
      case "application.properties"                  => MergeStrategy.concat
      case x                                         => MergeStrategy.first
    },
    assembly / mainClass := Some("com.example.notification.NotificationApplication")
  )
