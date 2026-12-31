from django.urls import path

from . import views

app_name = "dashboard"
urlpatterns = [
    path("", views.home, name="home"),
    path("customers/", views.customers, name="customers"),
    path("orders/", views.orders, name="orders"),
    path("user/", views.user_home, name="user_home"),
]