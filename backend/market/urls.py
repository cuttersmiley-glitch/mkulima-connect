from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views
router = DefaultRouter()
router.register("products", views.ProductViewSet, basename="product")
urlpatterns = [
    path("", include(router.urls)),
    path("register/", views.register),
    path("token/", TokenObtainPairView.as_view()),
    path("token/refresh/", TokenRefreshView.as_view()),
    path("me/", views.me),
    path("me/password/", views.change_password),
    path("password-reset/", views.password_reset),
    path("password-reset/confirm/", views.password_reset_confirm),
    path("orders/", views.orders),
    path("orders/<int:pk>/pay/", views.pay),
    path("orders/<int:pk>/verify/", views.verify_payment),
    path("mpesa/callback/", views.mpesa_callback),
    path("farmer/orders/", views.farmer_orders),
]
