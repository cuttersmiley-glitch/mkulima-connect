from decimal import Decimal
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Sum, F
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import BasePermission, SAFE_METHODS, AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import Product, Order, OrderItem, Payment
from .serializers import RegisterSerializer, ProductSerializer, OrderSerializer
from . import mpesa

def role_of(user):
    p = getattr(user, "profile", None)
    return p.role if p else None

class IsFarmerOwnerOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS: return True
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
        if q.get("category"): qs = qs.filter(category=q["category"])
        if q.get("location"): qs = qs.filter(location__icontains=q["location"])
        if q.get("mine") and self.request.user.is_authenticated: qs = qs.filter(farmer=self.request.user)
        elif self.action == "list": qs = qs.filter(quantity__gt=0)
        return qs
    def perform_create(self, s): s.save(farmer=self.request.user)

@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    s = RegisterSerializer(data=request.data); s.is_valid(raise_exception=True); s.save()
    return Response({"detail": "Registered. Please log in."}, status=201)

@api_view(["GET"])
def me(request):
    p = getattr(request.user, "profile", None)
    return Response({"id": request.user.id, "username": request.user.username, "role": role_of(request.user),
                     "phone": p.phone if p else "", "location": p.location if p else ""})

@api_view(["GET", "POST"])
def orders(request):
    if request.method == "GET":
        return Response(OrderSerializer(Order.objects.filter(buyer=request.user), many=True).data)
    items, phone = request.data.get("items", []), request.data.get("phone", "")
    if not items or not phone: return Response({"detail": "Items and phone are required."}, status=400)
    with transaction.atomic():
        order = Order.objects.create(buyer=request.user, phone=phone)
        total = Decimal("0")
        for it in items:
            prod = get_object_or_404(Product, pk=it.get("product"))
            qty = int(it.get("quantity", 0))
            if qty < 1 or qty > prod.quantity:
                transaction.set_rollback(True)
                return Response({"detail": f"Only {prod.quantity} {prod.unit} of {prod.name} available."}, status=400)
            OrderItem.objects.create(order=order, product=prod, quantity=qty, price=prod.price)
            total += prod.price * qty
        order.total = total; order.save()
    return Response(OrderSerializer(order).data, status=201)

def complete_payment(payment, receipt, success=True, desc=""):
    with transaction.atomic():
        if payment.status != "pending": return
        payment.status = "paid" if success else "failed"
        payment.receipt, payment.result_desc = receipt, desc
        payment.save()
        order = payment.order
        order.status = "paid" if success else "failed"; order.save()
        if success:
            for it in order.items.select_related("product"):
                Product.objects.filter(pk=it.product_id).update(quantity=F("quantity") - it.quantity)

@api_view(["POST"])
def pay(request, pk):
    order = get_object_or_404(Order, pk=pk, buyer=request.user)
    if order.status == "paid": return Response({"detail": "Already paid."}, status=400)
    try:
        res = mpesa.stk_push(order.phone, order.total, f"ORDER{order.id}")
    except Exception as e:
        return Response({"detail": f"M-Pesa error: {e}"}, status=502)
    if res.get("ResponseCode") != "0":
        return Response({"detail": res.get("errorMessage") or res.get("ResponseDescription", "STK push failed")}, status=400)
    payment = Payment.objects.create(order=order, checkout_request_id=res["CheckoutRequestID"])
    if res.get("simulated"): complete_payment(payment, "SIMULATED")
    return Response({"detail": "Check your phone and enter your M-Pesa PIN.", "simulated": bool(res.get("simulated"))})

@api_view(["POST"])
@permission_classes([AllowAny])
def mpesa_callback(request):
    cb = request.data.get("Body", {}).get("stkCallback", {})
    payment = Payment.objects.filter(checkout_request_id=cb.get("CheckoutRequestID")).first()
    if payment:
        receipt = ""
        for item in cb.get("CallbackMetadata", {}).get("Item", []):
            if item.get("Name") == "MpesaReceiptNumber": receipt = item.get("Value", "")
        complete_payment(payment, receipt, cb.get("ResultCode") == 0, cb.get("ResultDesc", ""))
    return Response({"ResultCode": 0, "ResultDesc": "Accepted"})

@api_view(["GET"])
def farmer_orders(request):
    if role_of(request.user) != "farmer": return Response({"detail": "Farmers only."}, status=403)
    items = OrderItem.objects.filter(product__farmer=request.user, order__status="paid").select_related("product", "order__buyer")
    earnings = items.aggregate(t=Sum(F("price") * F("quantity")))["t"] or 0
    rows = [{"order": i.order_id, "buyer": i.order.buyer.username, "phone": i.order.phone, "product": i.product.name,
             "quantity": i.quantity, "amount": i.price * i.quantity, "date": i.order.created} for i in items]
    return Response({"earnings": earnings, "rows": rows})
