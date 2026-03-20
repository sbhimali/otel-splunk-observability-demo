package com.example.notification

import org.slf4j.LoggerFactory
import org.springframework.stereotype.Service
import java.util.List as JList

@Service
class NotificationService(val repo: NotificationRepository):
  private val log = LoggerFactory.getLogger(getClass)

  def send(orderId: Long, customerId: String, channel: String,
           eventType: String, message: String): Notification =
    log.info(s"Sending $channel notification to $customerId for order $orderId [$eventType]")
    val notification = Notification(orderId, customerId, channel, eventType, message)
    val saved = repo.save(notification)
    log.info(s"Notification ${saved.id} sent")
    saved

  def getByOrder(orderId: Long): JList[Notification] =
    repo.findByOrderId(orderId)

  def getByCustomer(customerId: String): JList[Notification] =
    repo.findByCustomerId(customerId)

  def listAll(): JList[Notification] = repo.findAll()
