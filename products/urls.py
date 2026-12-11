
from django.urls import path
from . import views
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework_simplejwt.views import (TokenObtainPairView,TokenRefreshView,)
from rest_framework_simplejwt.views import TokenBlacklistView


urlpatterns = [
    path('api/products/', views.product_api, name='product_api'),
    path('api/products/<int:id>/', views.product_detail_api, name='product_detail_api'),
    path('api/token/', obtain_auth_token, name='api_token'),
    path('api/token/jwt/', TokenObtainPairView.as_view(), name='jwt_login'),
    path('api/token/jwt/refresh/', TokenRefreshView.as_view(), name='jwt_refresh'),
    path('api/token/jwt/logout/', TokenBlacklistView.as_view(), name='jwt_logout'),
]
