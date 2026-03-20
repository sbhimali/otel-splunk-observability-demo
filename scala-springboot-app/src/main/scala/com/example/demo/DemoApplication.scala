package com.example.demo

import org.springframework.boot.SpringApplication
import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.context.annotation.Bean
import org.springframework.web.client.RestTemplate

@SpringBootApplication
class DemoApplication:
  @Bean
  def restTemplate(): RestTemplate = new RestTemplate()

object DemoApplication:
  def main(args: Array[String]): Unit =
    SpringApplication.run(classOf[DemoApplication], args*)
