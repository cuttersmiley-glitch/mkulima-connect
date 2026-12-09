from decimal import Decimal
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Sum, F
from django.shortcuts import get_object_or_404
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import viewsets, filters
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import BasePermission, SAFE_METHODS, AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import Product, Order, OrderItem, Payment
from .serializers import RegisterSerializer, ProductSerializer, OrderSerializer, ProfileUpdateSerializer
from . import mpesa

DELIVERY_FEE = Decimal("150")


def role_of(user):
    p = getattr(user, "profile", None)
    return p.role if p else None


class IsFarmerOwnerOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and role_of(request.user) == "farmer"

    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or obj.farmer_id == request.user.id


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsFarmerOwnerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "location", "description"]
    ordering_fields = ["price", "created"]

    def get_queryset(self):
        qs = Product.objects.select_related("farmer")
        q = self.request.query_params
        if q.get("category"):
            qs = qs.filter(category=q["category"])
        if q.get("location"):
            qs = qs.filter(location__icontains=q["location"])
        if q.get("mine") and self.request.user.is_authenticated:
            qs = qs.filter(farmer=self.request.user)
        elif self.action == "list":
            qs = qs.filter(quantity__gt=0)
        return qs

    def perform_create(self, s):
        s.save(farmer=self.request.user)


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    s = RegisterSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    s.save()
    return Response({"detail": "Registered. Please log in."}, status=201)


def me_payload(request):
    u = request.user
    p = getattr(u, "profile", None)
    avatar = request.build_absolute_uri(p.avatar.url) if p and p.avatar else None
    return {"id": u.id, "username": u.username, "email": u.email, "role": role_of(u),
            "phone": p.phone if p else "", "location": p.location if p else "", "avatar": avatar}


@api_view(["GET", "PATCH"])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def me(request):
    if request.method == "PATCH":
        p = getattr(request.user, "profile", None)
        if not p:
            return Response({"detail": "This account has no profile."}, status=400)
        s = ProfileUpdateSerializer(data=request.data, partial=True, context={"user": request.user})
        s.is_valid(raise_exception=True)
        d = s.validated_data
        if "email" in d:
            request.user.email = d["email"]
            request.user.save()
        for k in ("phone", "location", "avatar"):
            if k in d:
                setattr(p, k, d[k])
        p.save()
    return Response(me_payload(request))


@api_view(["POST"])
def change_password(request):
    old = request.data.get("old_password", "")
    new = request.data.get("new_password", "")
    if not request.user.check_password(old):
        return Response({"detail": "Current password is incorrect."}, status=400)
    if len(new) < 6:
        return Response({"detail": "New password must be at least 6 characters."}, status=400)
    request.user.set_password(new)
    request.user.save()
    return Response({"detail": "Password changed."})


@api_view(["POST"])
@permission_classes([AllowAny])
def password_reset(request):
    email = (request.data.get("email") or "").strip()
    user = User.objects.filter(email__iexact=email, is_active=True).first() if email else None
    if user:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        link = f"{settings.FRONTEND_URL}/reset/{uid}/{default_token_generator.make_token(user)}"
        try:
            send_mail("Reset your MkulimaConnect password",
                      f"Hello {user.username},\n\nClick this link to set a new password:\n{link}\n\n"
                      "If you did not ask for this, ignore this email.",
                      settings.DEFAULT_FROM_EMAIL, [user.email])
        except Exception as e:
            print("EMAIL ERROR:", e)
    return Response({"detail": "If that email is registered, a reset link has been sent."})


@api_view(["POST"])
@permission_classes([AllowAny])
def password_reset_confirm(request):
    try:
        user = User.objects.get(pk=urlsafe_base64_decode(request.data.get("uid", "")).decode())
    except Exception:
        user = None
    new = request.data.get("new_password", "")
    if not user or not default_token_generator.check_token(user, request.data.get("token", "")):
        return Response({"detail": "This reset link is invalid or has expired."}, status=400)
    if len(new) < 6:
        return Response({"detail": "Password must be at least 6 characters."}, status=400)
    user.set_password(new)
    user.save()
    return Response({"detail": "Password updated. You can now log in."})


@api_view(["GET", "POST"])
def orders(request):
    if request.method == "GET":
        return Response(OrderSerializer(Order.objects.filter(buyer=request.user), many=True).data)

    items = request.data.get("items", [])
    phone = request.data.get("phone", "")
    method = request.data.get("delivery_method", "pickup")
    address = (request.data.get("delivery_address") or "").strip()

    if not items or not phone:
        return Response({"detail": "Items and phone are required."}, status=400)
    if method not in ("pickup", "delivery"):
        return Response({"detail": "Invalid delivery method."}, status=400)
    if method == "delivery" and not address:
        return Response({"detail": "Delivery address is required."}, status=400)

    with transaction.atomic():
        order = Order.objects.create(buyer=request.user, phone=phone,
                                     delivery_method=method, delivery_address=address)
        total = Decimal("0")
        for it in items:
            prod = get_object_or_404(Product, pk=it.get("product"))
            qty = int(it.get("quantity", 0))
            if qty < 1 or qty > prod.quantity:
                transaction.set_rollback(True)
                return Response({"detail": f"Only {prod.quantity} {prod.unit} of {prod.name} available."}, status=400)
            OrderItem.objects.create(order=order, product=prod, quantity=qty, price=prod.price)
            total += prod.price * qty
        fee = DELIVERY_FEE if method == "delivery" else Decimal("0")
        order.delivery_fee = fee
        order.total = total + fee
        order.save()
    return Response(OrderSerializer(order).data, status=201)


def complete_payment(payment, receipt, success=True, desc=""):
    with transaction.atomic():
        if payment.status != "pending":
            return
        payment.status = "paid" if success else "failed"
        payment.receipt, payment.result_desc = receipt, desc
        payment.save()
        order = payment.order
        order.status = "paid" if success else "failed"
        order.save()
        if success:
            for it in order.items.select_related("product"):
                Product.objects.filter(pk=it.product_id).update(quantity=F("quantity") - it.quantity)


@api_view(["POST"])
def pay(request, pk):
    order = get_object_or_404(Order, pk=pk, buyer=request.user)
    if order.status == "paid":
        return Response({"detail": "Already paid."}, status=400)
    try:
        res = mpesa.stk_push(order.phone, order.total, f"ORDER{order.id}")
    except Exception as e:
        return Response({"detail": f"M-Pesa error: {e}"}, status=502)
    if res.get("ResponseCode") != "0":
        return Response({"detail": res.get("errorMessage") or res.get("ResponseDescription", "STK push failed")}, status=400)
    payment = Payment.objects.create(order=order, checkout_request_id=res["CheckoutRequestID"])
    if res.get("simulated"):
        complete_payment(payment, "SIMULATED")
    return Response({"detail": "Check your phone and enter your M-Pesa PIN.", "simulated": bool(res.get("simulated"))})


@api_view(["POST"])
@permission_classes([AllowAny])
def mpesa_callback(request):
    cb = request.data.get("Body", {}).get("stkCallback", {})
    payment = Payment.objects.filter(checkout_request_id=cb.get("CheckoutRequestID")).first()
    if payment:
        receipt = ""
        for item in cb.get("CallbackMetadata", {}).get("Item", []):
            if item.get("Name") == "MpesaReceiptNumber":
                receipt = item.get("Value", "")
        complete_payment(payment, receipt, cb.get("ResultCode") == 0, cb.get("ResultDesc", ""))
    return Response({"ResultCode": 0, "ResultDesc": "Accepted"})


@api_view(["GET"])
def farmer_orders(request):
    if role_of(request.user) != "farmer":
        return Response({"detail": "Farmers only."}, status=403)
    items = OrderItem.objects.filter(product__farmer=request.user, order__status="paid").select_related("product", "order__buyer")
    earnings = items.aggregate(t=Sum(F("price") * F("quantity")))["t"] or 0
    rows = [{"order": i.order_id, "buyer": i.order.buyer.username, "phone": i.order.phone, "product": i.product.name,
             "quantity": i.quantity, "amount": i.price * i.quantity, "date": i.order.created,
             "delivery_method": i.order.delivery_method, "delivery_address": i.order.delivery_address} for i in items]
    return Response({"earnings": earnings, "rows": rows})

@api_view(["POST"])
def verify_payment(request, pk):
    order = get_object_or_404(Order, pk=pk, buyer=request.user)
    payment = order.payments.order_by("-created").first()
    if (order.status == "pending" and payment and payment.status == "pending"
            and not payment.checkout_request_id.startswith("SIM-")):
        try:
            res = mpesa.stk_query(payment.checkout_request_id)
            code = res.get("ResultCode")
            # 4999 means "still processing": keep waiting instead of failing
            if code is not None and str(code) != "4999":
                complete_payment(payment, "VERIFIED" if str(code) == "0" else "",
                                 str(code) == "0", res.get("ResultDesc", ""))
                order.refresh_from_db()
                payment.refresh_from_db()
        except Exception:
            pass
    return Response({"status": order.status, "detail": payment.result_desc if payment else ""})