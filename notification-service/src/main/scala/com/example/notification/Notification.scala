package com.example.notification

import jakarta.persistence.*
import java.time.Instant
import scala.beans.BeanProperty

@Entity
@Table(name = "notifications")
class Notification:
  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  @BeanProperty
  var id: Long = 0

  @Column(nullable = false)
  @BeanProperty
  var orderId: Long = 0

  @Column(nullable = false)
  @BeanProperty
  var customerId: String = ""

  @Column(nullable = false)
  @BeanProperty
  var channel: String = ""   // EMAIL, SMS, PUSH

  @Column(nullable = false)
  @BeanProperty
  var eventType: String = "" // ORDER_PLACED, ORDER_CANCELLED, ORDER_FULFILLED

  @Column(nullable = false, length = 512)
  @BeanProperty
  var message: String = ""

  @Column(nullable = false)
  @BeanProperty
  var status: String = "SENT" // SENT, FAILED, PENDING

  @Column(nullable = false)
  @BeanProperty
  var createdAt: Instant = Instant.now()

object Notification:
  def apply(orderId: Long, customerId: String, channel: String,
            eventType: String, message: String): Notification =
    val n = new Notification
    n.orderId    = orderId
    n.customerId = customerId
    n.channel    = channel
    n.eventType  = eventType
    n.message    = message
    n.status     = "SENT"
    n.createdAt  = Instant.now()
    n
