from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLES = [("farmer", "Farmer"), ("buyer", "Buyer")]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLES)
    phone = models.CharField(max_length=15, blank=True)
    location = models.CharField(max_length=100, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    def __str__(self): return f"{self.user.username} ({self.role})"

class Product(models.Model):
    CATEGORIES = [("fruits", "Fruits"), ("vegetables", "Vegetables"), ("grains", "Grains"),
                  ("tubers", "Tubers"), ("tea", "Tea & Coffee"), ("other", "Other")]
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORIES, default="other")
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=20, default="kg")
    quantity = models.PositiveIntegerField(default=0)
    location = models.CharField(max_length=100, blank=True)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]
    def __str__(self): return self.name

class Order(models.Model):
    STATUS = [("pending", "Pending"), ("paid", "Paid"), ("failed", "Failed")]
    DELIVERY = [("pickup", "Pickup"), ("delivery", "Delivery")]
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    phone = models.CharField(max_length=15)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    delivery_method = models.CharField(max_length=10, choices=DELIVERY, default="pickup")
    delivery_address = models.CharField(max_length=200, blank=True)
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    created = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created"]

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

class Payment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
    checkout_request_id = models.CharField(max_length=100, unique=True)
    receipt = models.CharField(max_length=50, blank=True)
    status = models.CharField(max_length=10, default="pending")
    result_desc = models.CharField(max_length=255, blank=True)
    created = models.DateTimeField(auto_now_add=True)