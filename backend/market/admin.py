import os
from django.contrib import admin
from .models import Profile, Product, Order, OrderItem, Payment

# "View site" link in the admin points to the React frontend
admin.site.site_url = os.environ.get("FRONTEND_URL", "http://localhost:5173")
admin.site.site_header = "MkulimaConnect Admin"
admin.site.site_title = "MkulimaConnect"
admin.site.index_title = "Manage users, produce, orders and payments"

COMMISSION = 0.04  # 4% platform fee

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "location")
    list_filter = ("role",)
    search_fields = ("user__username", "phone", "location")

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "farmer", "category", "price", "quantity", "location")
    list_filter = ("category", "location")
    search_fields = ("name", "farmer__username")

class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "buyer", "total", "commission", "status", "created")
    list_filter = ("status", "created")
    search_fields = ("buyer__username", "phone")
    date_hierarchy = "created"
    inlines = [ItemInline]

    @admin.display(description="Platform fee (4%)")
    def commission(self, obj):
        if obj.status != "paid":
            return "0.00"
        return f"{float(obj.total) * COMMISSION:.2f}"

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "receipt", "status", "result_desc", "created")
    list_filter = ("status",)
    search_fields = ("receipt", "checkout_request_id")