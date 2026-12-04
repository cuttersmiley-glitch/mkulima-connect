from django.contrib import admin
from .models import Profile, Product, Order, OrderItem, Payment
admin.site.register(Profile)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "farmer", "price", "quantity", "location"); search_fields = ("name",)
class ItemInline(admin.TabularInline):
    model = OrderItem; extra = 0
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "buyer", "total", "status", "created"); inlines = [ItemInline]
admin.site.register(Payment)
