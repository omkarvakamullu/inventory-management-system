from django.db import models
from django.conf import settings

class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.FloatField()
    quantity = models.IntegerField()
    minimum_stock = models.IntegerField(default=5)

# Create your models here.

class InventoryActivity(models.Model):
    
    ACTION_CHOICES = [
        ('ADD', 'Product Added'),
        ('EDIT', 'Product Updated'),
        ('DELETE', 'Product Deleted'),
    ]

    product_name = models.CharField(max_length=100)
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_name} - {self.action}"

class StockTransaction(models.Model):
    product_name = models.CharField(max_length=100, blank=True, default="")
    user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True
)
    
    TRANSACTION_TYPES = [
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    transaction_type = models.CharField(
        max_length=3,
        choices=TRANSACTION_TYPES
    )

    quantity = models.PositiveIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
            name = self.product_name or (
            self.product.name if self.product else "Deleted Product"
        )
            return f"{name} - {self.transaction_type}"

    