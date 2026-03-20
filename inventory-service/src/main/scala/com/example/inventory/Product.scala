package com.example.inventory

import jakarta.persistence.*
import scala.beans.BeanProperty

@Entity
@Table(name = "products")
class Product:
  @Id
  @BeanProperty
  var productId: String = ""

  @Column(nullable = false)
  @BeanProperty
  var name: String = ""

  @Column(nullable = false)
  @BeanProperty
  var stockLevel: Int = 0

  @Column(nullable = false)
  @BeanProperty
  var price: Double = 0.0

  @Column(nullable = false)
  @BeanProperty
  var category: String = ""

object Product:
  def apply(productId: String, name: String, stock: Int, price: Double, category: String): Product =
    val p = new Product
    p.productId  = productId
    p.name       = name
    p.stockLevel = stock
    p.price      = price
    p.category   = category
    p
