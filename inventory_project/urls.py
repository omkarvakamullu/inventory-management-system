"""
URL configuration for inventory_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path,include
from products import views


urlpatterns = [
    path("admin/", admin.site.urls),
    path('', views.home),
    path('products/', views.product_list),
    path('add-product/', views.add_product),
    path('edit-product/<int:id>/', views.edit_product),
    path('delete-product/<int:id>/', views.delete_product),
    path('low-stock/', views.low_stock),
    path('summary/', views.inventory_summary),
    path('stock-in/<int:id>/', views.update_stock, {'transaction_type': 'IN'}),
    path('stock-out/<int:id>/', views.update_stock, {'transaction_type': 'OUT'}),
    path('transaction-history/', views.transaction_history),
    path('register/', views.register),
    path('login/', views.user_login),
    path('logout/', views.user_logout),
    path('export-csv/', views.export_products_csv, name='export_csv'),
    path('', include('products.urls')),
]
