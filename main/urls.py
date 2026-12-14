from django.urls import path
from . import views

app_name = "main"

urlpatterns = [
    path("", views.home, name="home"),
    path("shop/", views.shop, name="shop"),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart, name="cart"),
    path("api/cart-summary/", views.cart_summary_api, name="cart_summary_api"),
    path("checkout/", views.checkout, name="checkout"),
    path("order-confirmed/<str:order_number>/", views.order_success, name="order_success"),
    path("legal/", views.legal, name="legal"),
]
