package com.example.inventory

import org.slf4j.LoggerFactory
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional
import java.util.List as JList

@Service
class InventoryService(val repo: ProductRepository):
  private val log = LoggerFactory.getLogger(getClass)

  def getProduct(productId: String): Product =
    repo.findById(productId)
      .orElseThrow(() => new RuntimeException(s"Product not found: $productId"))

  def listAll(): JList[Product] = repo.findAll()

  def listByCategory(category: String): JList[Product] = repo.findByCategory(category)

  @Transactional
  def reserveStock(productId: String, quantity: Int): Product =
    log.info(s"Reserving $quantity units of $productId")
    val updated = repo.decrementStock(productId, quantity)
    if updated == 0 then
      throw new RuntimeException(s"Insufficient stock for $productId (requested $quantity)")
    log.info(s"Reserved $quantity units of $productId")
    getProduct(productId)

  @Transactional
  def releaseStock(productId: String, quantity: Int): Product =
    log.info(s"Releasing $quantity units of $productId")
    repo.incrementStock(productId, quantity)
    getProduct(productId)

  @Transactional
  def restock(productId: String, quantity: Int): Product =
    log.info(s"Restocking $productId with $quantity units")
    repo.incrementStock(productId, quantity)
    getProduct(productId)
