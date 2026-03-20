package com.example.inventory

import org.springframework.boot.SpringApplication
import org.springframework.boot.autoconfigure.SpringBootApplication

@SpringBootApplication
class InventoryApplication

object InventoryApplication:
  def main(args: Array[String]): Unit =
    SpringApplication.run(classOf[InventoryApplication], args*)
