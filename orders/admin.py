from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "customer", "subject", "deadline", "status", "created_at")
    list_filter = ("status", "deadline")
    list_editable = ("status",)
    search_fields = ("title", "subject", "customer__email", "customer__name")