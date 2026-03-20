package com.example.inventory

import org.springframework.data.jpa.repository.{JpaRepository, Modifying, Query}
import org.springframework.data.repository.query.Param
import java.util.List as JList

trait ProductRepository extends JpaRepository[Product, String]:
  def findByCategory(category: String): JList[Product]

  @Modifying
  @Query("UPDATE Product p SET p.stockLevel = p.stockLevel - :qty WHERE p.productId = :id AND p.stockLevel >= :qty")
  def decrementStock(@Param("id") productId: String, @Param("qty") quantity: Int): Int

  @Modifying
  @Query("UPDATE Product p SET p.stockLevel = p.stockLevel + :qty WHERE p.productId = :id")
  def incrementStock(@Param("id") productId: String, @Param("qty") quantity: Int): Int
