import re
from django.contrib.auth.models import User
from django.db.models import Q
from rest_framework import serializers
from .models import Profile, Product, Order, OrderItem


def clean_phone(v, exclude_user=None):
    p = re.sub(r"[\s\-+]", "", v or "")
    if p.startswith("0"):
        p = "254" + p[1:]
    if not re.fullmatch(r"254[17]\d{8}", p):
        raise serializers.ValidationError("Enter a valid Kenyan number, e.g. 0712345678.")
    qs = Profile.objects.filter(Q(phone=p) | Q(phone="0" + p[3:]))
    if exclude_user:
        qs = qs.exclude(user=exclude_user)
    if qs.exists():
        raise serializers.ValidationError("This phone number is already registered.")
    return p


def check_email(v, exclude_user=None):
    qs = User.objects.filter(email__iexact=v)
    if exclude_user:
        qs = qs.exclude(pk=exclude_user.pk)
    if qs.exists():
        raise serializers.ValidationError("This email is already registered.")
    return v


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)
    role = serializers.ChoiceField(choices=["farmer", "buyer"])
    phone = serializers.CharField()
    location = serializers.CharField(required=False, allow_blank=True)

    def validate_username(self, v):
        if User.objects.filter(username__iexact=v).exists():
            raise serializers.ValidationError("Username taken.")
        return v

    def validate_email(self, v):
        return check_email(v)

    def validate_phone(self, v):
        return clean_phone(v)

    def create(self, d):
        u = User.objects.create_user(d["username"], email=d["email"], password=d["password"])
        Profile.objects.create(user=u, role=d["role"], phone=d["phone"], location=d.get("location", ""))
        return u


class ProfileUpdateSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(required=False)
    location = serializers.CharField(required=False, allow_blank=True)
    avatar = serializers.ImageField(required=False)

    def validate_email(self, v):
        return check_email(v, self.context["user"])

    def validate_phone(self, v):
        return clean_phone(v, self.context["user"])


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