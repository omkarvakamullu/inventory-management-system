from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, StockTransaction,InventoryActivity
from django.db.models import Sum, F
from django.db import transaction,models
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
import csv
from django.http import HttpResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import ProductSerializer
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.decorators import permission_classes



@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticatedOrReadOnly])
def product_detail_api(request, id):

    product = get_object_or_404(Product, id=id)

    if request.method == 'GET':

        serializer = ProductSerializer(product)

        return Response(serializer.data)

    elif request.method == 'PUT':

        serializer = ProductSerializer(product, data=request.data, partial=True)

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(serializer.errors, status=400)

    elif request.method == 'PATCH':
    
        serializer = ProductSerializer(product, data=request.data, partial=True)

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(serializer.errors, status=400)

    elif request.method == 'DELETE':
    
        product.delete()

        return Response(status=204)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def product_api(request):

    if request.method == 'GET':

        products = Product.objects.all()

        serializer = ProductSerializer(products, many=True)

        return Response(serializer.data)

    elif request.method == 'POST':

        serializer = ProductSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data, status=201)

        return Response(serializer.errors, status=400)



@login_required
def update_stock(request, id, transaction_type):
    product = get_object_or_404(Product, id=id)

    if transaction_type not in ["IN", "OUT"]:
        return redirect("/products/")

    if request.method == "POST":
        try:
            quantity = int(request.POST.get("quantity"))
        except (ValueError, TypeError):
            return render(request, "products/update_stock.html", {
                "product": product,
                "transaction_type": transaction_type,
                "error": "Please enter a valid number."
            })

        if quantity <= 0:
            return render(request, "products/update_stock.html", {
                "product": product,
                "transaction_type": transaction_type,
                "error": "Enter a valid quantity."
            })

        if transaction_type == "OUT" and quantity > product.quantity:
            return render(request, "products/update_stock.html", {
                "product": product,
                "transaction_type": transaction_type,
                "error": "Not enough stock available."
            })

        with transaction.atomic():
            if transaction_type == "IN":
                product.quantity += quantity
            else:
                product.quantity -= quantity

            product.save()

            StockTransaction.objects.create(
                product=product,
                product_name=product.name,
                transaction_type=transaction_type,
                quantity=quantity,
                user=request.user
            )

        return redirect("/products/")

    return render(request, "products/update_stock.html", {
        "product": product,
        "transaction_type": transaction_type
    })

def home(request):
    
    total_products = Product.objects.count()

    low_stock_count = Product.objects.filter(
        quantity__lt=models.F("minimum_stock")
    ).count()

    total_value = Product.objects.aggregate(
        total=Sum(F("price") * F("quantity"))
    )["total"] or 0

    return render(request, "products/home.html", {
        "total_products": total_products,
        "low_stock_count": low_stock_count,
        "total_value": total_value,
    })


@login_required
def add_product(request):

    if request.method == "POST":

        name = request.POST.get("name")
        price = request.POST.get("price")
        quantity = request.POST.get("quantity")
        minimum_stock = request.POST.get("minimum_stock")

        if not price:
            return render(request, "products/add_product.html", {
            "error": "Price cannot be empty."
        })

        if not quantity:
            return render(request, "products/add_product.html", {
            "error": "Quantity cannot be empty."
        })

          # Check product name
        if not name or not name.strip():
                return render(request, "products/add_product.html", {
                    "error": "Product name cannot be empty."
                })

        if Product.objects.filter(name__iexact=name.strip()).exists():
                return render(request, "products/add_product.html", {
                    "error": "This product already exists."
                })

        try:
            price = float(price)
        except ValueError:
            return render(request, "products/add_product.html", {
                "error": "Please enter a valid price."
            })

        if price <= 0:
            return render(request, "products/add_product.html", {
                "error": "Price must be greater than zero."
            })

        try:
            quantity = int(quantity)
        except ValueError:
            return render(request, "products/add_product.html", {
                "error": "Please enter a valid quantity."
            })

        if quantity < 0:
            return render(request, "products/add_product.html", {
                "error": "Quantity cannot be negative."
            })

        if not minimum_stock:
                return render(request, "products/add_product.html", {
                "error": "Minimum stock level cannot be empty."
            })

        try:
            minimum_stock = int(minimum_stock)
        except ValueError:
            return render(request, "products/add_product.html", {
                "error": "Please enter a valid minimum stock level."
            })

        if minimum_stock < 0:
            return render(request, "products/add_product.html", {
                "error": "Minimum stock level cannot be negative."
            })

        product = Product.objects.create(
            name=name,
            price=price,
            quantity=quantity,
            minimum_stock=minimum_stock
        )

        InventoryActivity.objects.create(
            product_name=product.name,
            action='ADD',
            user=request.user
        )

        return redirect("/products/")

    return render(request, "products/add_product.html")

def product_list(request):
    
    search = request.GET.get("search")

    if search:
            products = Product.objects.filter(name__icontains=search)
    else:
            products = Product.objects.all()

    return render(
        request,
        "products/products.html",
        {"products": products}
    )

@login_required
def edit_product(request, id):
    
    product = Product.objects.get(id=id)

    if request.method == "POST":

        name = request.POST.get("name")
        price = request.POST.get("price")
        quantity = request.POST.get("quantity")
        minimum_stock = request.POST.get("minimum_stock")

        if not name or not name.strip():
            return render(request, "products/edit_product.html", {
            "product": product,
            "error": "Product name cannot be empty."
        })

        if Product.objects.filter(name__iexact=name.strip()).exclude(id=product.id).exists():
            return render(request, "products/edit_product.html", {
            "product": product,
            "error": "This product name already exists."
        })

        if not price:
            return render(request, "products/edit_product.html", {
            "product": product,
            "error": "Price cannot be empty."
        })

        try:
            price = float(price)
        except ValueError:
            return render(request, "products/edit_product.html", {
                "product": product,
                "error": "Please enter a valid price."
            })

        if price <= 0:
            return render(request, "products/edit_product.html", {
                "product": product,
                "error": "Price must be greater than zero."
            })

        if not quantity:
                return render(request, "products/edit_product.html", {
                "product": product,
                "error": "Quantity cannot be empty."
            })

        try:
            quantity = int(quantity)
        except ValueError:
            return render(request, "products/edit_product.html", {
                "product": product,
                "error": "Please enter a valid quantity."
            })

        if quantity < 0:
            return render(request, "products/edit_product.html", {
                "product": product,
                "error": "Quantity cannot be negative."
            })

        if not minimum_stock:
                return render(request, "products/edit_product.html", {
                "product": product,
                "error": "Minimum stock level cannot be empty."
            })

        try:
            minimum_stock = int(minimum_stock)
        except ValueError:
            return render(request, "products/edit_product.html", {
                "product": product,
                "error": "Please enter a valid minimum stock level."
            })

        if minimum_stock < 0:
            return render(request, "products/edit_product.html", {
                "product": product,
                "error": "Minimum stock level cannot be negative."
            })

        product.name = name
        product.price = price
        product.quantity = quantity
        product.minimum_stock = minimum_stock

        product.save()
        InventoryActivity.objects.create(
            product_name=product.name,
            action='EDIT',
            user=request.user
        )

        return redirect("/products/")

    return render(
        request,
        "products/edit_product.html",
        {"product": product}
    )


@login_required
def delete_product(request, id):
    
    product = Product.objects.get(id=id)

    product.delete()
    InventoryActivity.objects.create(
        product_name=product.name,
        action='DELETE',
        user=request.user
    )

    return redirect("/products/")


def low_stock(request):
    
    products = Product.objects.filter(quantity__lt=models.F("minimum_stock"))

    return render(
        request,
        "products/low_stock.html",
        {"products": products}
    )

def inventory_summary(request):
    
    total_products = Product.objects.count()

    total_quantity = Product.objects.aggregate(
        Sum("quantity"))["quantity__sum"]

    total_value = Product.objects.aggregate(
    total=Sum(F("price") * F("quantity")))["total"]

    low_stock_count = Product.objects.filter(
        quantity__gt=0,
        quantity__lt=models.F("minimum_stock")
    ).count()

    out_of_stock_count = Product.objects.filter(
        quantity=0
    ).count()

    in_stock_count = Product.objects.filter(
        quantity__gt=0,
        quantity__gte=models.F("minimum_stock")
    ).count()

    products = Product.objects.annotate(
        stock_value=F("price") * F("quantity")
    )
    return render(
        request,
        "products/summary.html",
        {
            "total_products": total_products,
            "total_quantity": total_quantity,
            "total_value": total_value,
            "low_stock_count": low_stock_count,
            "products": products,
            "in_stock_count": in_stock_count,
            "out_of_stock_count": out_of_stock_count,
        }
    )
# Create your views here.


def transaction_history(request):
    
    transactions = StockTransaction.objects.all()
    activities = InventoryActivity.objects.all()

    history = []

    for transaction in transactions:
        history.append({
            "created_at": transaction.created_at,
            "type": "stock",
            "record": transaction
        })

    for activity in activities:
        history.append({
            "created_at": activity.created_at,
            "type": "activity",
            "record": activity
        })

    history.sort(
        key=lambda item: item["created_at"],
        reverse=True
    )

    return render(request, "products/transaction_history.html", {
        "history": history
    })


def register(request):
    
    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")

        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")

        else:
            User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            messages.success(request, "Registration successful. Please login.")
            return redirect("/login/")

    return render(request, "products/register.html")


def user_login(request):
    
    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth_login(request, user)
            return redirect("/")

        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "products/login.html")

def user_logout(request):
    auth_logout(request)
    return redirect("/")


def export_products_csv(request):
    
    products = Product.objects.all()

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="inventory.csv"'

    writer = csv.writer(response)

    writer.writerow([
        "Product Name",
        "Price",
        "Quantity",
        "Minimum Stock"
    ])

    for product in products:
        writer.writerow([
            product.name,
            product.price,
            product.quantity,
            product.minimum_stock
        ])

    return response