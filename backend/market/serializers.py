from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Profile, Product, Order, OrderItem

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, min_length=6)
    role = serializers.ChoiceField(choices=["farmer", "buyer"])
    phone = serializers.CharField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True)
    def validate_username(self, v):
        if User.objects.filter(username=v).exists(): raise serializers.ValidationError("Username taken.")
        return v
    def create(self, d):
        u = User.objects.create_user(d["username"], password=d["password"])
        Profile.objects.create(user=u, role=d["role"], phone=d.get("phone", ""), location=d.get("location", ""))
        return u

class ProductSerializer(serializers.ModelSerializer):
    farmer_name = serializers.CharField(source="farmer.username", read_only=True)
    class Meta:
        model = Product
        fields = ["id", "farmer", "farmer_name", "name", "category", "description", "price", "unit",
                  "quantity", "location", "image", "created"]
        read_only_fields = ["farmer"]

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    class Meta:
        model = OrderItem
        fields = ["product", "product_name", "quantity", "price"]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    class Meta:
        model = Order
        fields = ["id", "phone", "total", "status", "created", "items",
                  "delivery_method", "delivery_address", "delivery_fee"]
