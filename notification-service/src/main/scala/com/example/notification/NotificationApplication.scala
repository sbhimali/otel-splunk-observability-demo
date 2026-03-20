package com.example.notification

import org.springframework.boot.SpringApplication
import org.springframework.boot.autoconfigure.SpringBootApplication

@SpringBootApplication
class NotificationApplication

object NotificationApplication:
  def main(args: Array[String]): Unit =
    SpringApplication.run(classOf[NotificationApplication], args*)
