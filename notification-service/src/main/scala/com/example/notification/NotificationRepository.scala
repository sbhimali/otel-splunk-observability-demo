package com.example.notification

import org.springframework.data.jpa.repository.JpaRepository
import java.util.List as JList

trait NotificationRepository extends JpaRepository[Notification, Long]:
  def findByOrderId(orderId: Long): JList[Notification]
  def findByCustomerId(customerId: String): JList[Notification]
  def findByEventType(eventType: String): JList[Notification]
  def findByChannel(channel: String): JList[Notification]
