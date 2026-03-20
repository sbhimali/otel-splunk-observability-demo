package com.example.demo

import org.springframework.data.jpa.repository.{JpaRepository, Query}
import org.springframework.stereotype.Repository

@Repository
trait OrderRepository extends JpaRepository[Order, Long]:
  def findByStatus(status: String): java.util.List[Order]
  def findByCustomerId(customerId: String): java.util.List[Order]

  @Query("SELECT o FROM Order o WHERE o.productId = :productId ORDER BY o.createdAt DESC")
  def findRecentByProduct(productId: String): java.util.List[Order]
