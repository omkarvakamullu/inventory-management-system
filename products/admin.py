from django.contrib import admin
from .models import Product, StockTransaction

admin.site.register(StockTransaction)
admin.site.register(Product)
# Register your models here.
