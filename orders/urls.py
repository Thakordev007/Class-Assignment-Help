from django.urls import path

from . import views

app_name = "orders"
urlpatterns = [
    path("submit/", views.submit_order, name="submit"),
    path("my/", views.my_orders, name="my_orders"),
]