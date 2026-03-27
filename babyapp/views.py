# from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Category, Product, Cart, CartItem, Order, OrderItem
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    CartSerializer,
    CartItemSerializer,
    OrderSerializer,
    OrderItemSerializer
)


# ==============================
# ✅ CATEGORY VIEWSET
# ==============================
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    lookup_field = 'slug'
    permission_classes = [AllowAny]


# ==============================
# ✅ PRODUCT VIEWSET
# ==============================
# class ProductViewSet(viewsets.ModelViewSet):
#     queryset = Product.objects.filter(is_active=True)
#     serializer_class = ProductSerializer
#     lookup_field = 'slug'
#     permission_classes = [AllowAny]
# --------------------- 

from django.db.models import Q
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    lookup_field = 'slug'
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True)

        # ✅ GET category from query params
        category_id = self.request.query_params.get('category')

        if category_id:
            queryset = queryset.filter(category_id=category_id)


         # ✅ 🔍 Search filter (IMPORTANT)
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search)
            )  

        return queryset


# ==============================
# ✅ CART ITEM VIEWSET
# ==============================
class CartItemViewSet(viewsets.ModelViewSet):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user)

    def update(self, request, *args, **kwargs):
        item = self.get_object()  # get by URL <id>
        quantity = int(request.data.get('quantity', item.quantity))
        item.quantity = quantity
        item.save()
        serializer = self.get_serializer(item)
        return Response(serializer.data)    


# ==============================
# ✅ CART VIEWSET
# ==============================
class CartViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    # 🔹 Get Cart
    def list(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    # 🔹 Add to Cart
    @action(detail=False, methods=['post'])
    def add(self, request):
        user = request.user
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))
        age_group = request.data.get('age_group')

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({"error": "Product not found"}, status=404)

        cart, _ = Cart.objects.get_or_create(user=user)

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            age_group=age_group,
            defaults={'quantity': quantity}
        )

        if not created:
            item.quantity += quantity
            item.save()

        return Response({"message": "Added to cart"})


    # 🔹 Remove item
    @action(detail=False, methods=['post'])
    def remove(self, request):
        item_id = request.data.get('item_id')

        try:
            item = CartItem.objects.get(id=item_id, cart__user=request.user)
            item.delete()
            return Response({"message": "Item removed"})
        except CartItem.DoesNotExist:
            return Response({"error": "Item not found"}, status=404)


    # 🔹 Update quantity (override built-in update, no @action)   
    def update(self, request):
        item_id = request.data.get('item_id')
        quantity = int(request.data.get('quantity'))

        try:
            item = CartItem.objects.get(id=item_id, cart__user=request.user)
            item.quantity = quantity
            item.save()
            return Response({"message": "Quantity updated"})
        except CartItem.DoesNotExist:
            return Response({"error": "Item not found"}, status=404)


# ==============================
# ✅ ORDER ITEM VIEWSET
# ==============================
class OrderItemViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return OrderItem.objects.filter(order__user=self.request.user)


# ==============================
# ✅ ORDER VIEWSET
# ==============================
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

    # 🔥 Checkout (Create Order)
    def create(self, request):
        user = request.user
        cart = user.cart
        data = request.data

        # ✅ Calculate totals
        subtotal = cart.get_cart_total()
        tax = subtotal * 0.05
        shipping = 99
        total = subtotal + tax + shipping

        # ✅ Create Order
        order = Order.objects.create(
            user=user,
            email=data.get('email'),
            country_region=data.get('country'),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            address=data.get('address'),
            city=data.get('city'),
            state=data.get('state'),
            pincode=data.get('pincode'),
            phone_number=data.get('phone'),
            payment_method=data.get('payment_method'),
            subtotal=subtotal,
            tax=tax,
            total=total
        )

        # ✅ Create Order Items
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
                age_group=item.age_group
            )

        # ✅ Clear Cart
        cart.items.all().delete()

        return Response({
            "message": "Order placed successfully",
            "order_number": order.order_number,
            "total": total
        })





# from rest_framework import generics
# from django.contrib.auth.models import User
# from .serializers import RegisterSerializer

# class RegisterView(generics.CreateAPIView):
#     queryset = User.objects.all()
#     serializer_class = RegisterSerializer



from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import RegisterSerializer

@api_view(['POST'])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "User created successfully"})
    
    return Response(serializer.errors, status=400)







from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status

@api_view(['POST'])
def login(request):
    email = request.data.get('email')
    password = request.data.get('password')

    # 🔍 find user by email
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "Invalid email"}, status=status.HTTP_400_BAD_REQUEST)

    # 🔐 authenticate using username internally
    user = authenticate(username=user.username, password=password)

    if user is None:
        return Response({"error": "Invalid password"}, status=status.HTTP_400_BAD_REQUEST)

    # 🎟 generate tokens
    refresh = RefreshToken.for_user(user)

    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    })    















from decimal import Decimal
from rest_framework.decorators import api_view, permission_classes

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_order(request):
    """
    Create order from cart items.
    """
    user = request.user
    data = request.data

    # Get cart items
    try:
        cart = Cart.objects.get(user=user)
        cart_items = cart.items.all()
        if not cart_items:
            return Response({"error": "Cart is empty"}, status=400)
    except Cart.DoesNotExist:
        return Response({"error": "Cart not found"}, status=404)

    # Calculate subtotal and total
    subtotal = sum(item.get_item_total() for item in cart_items)
    flat_rate = Decimal('99.00')
    tax = subtotal * Decimal('0.15')  # Example 15% GST
    total = subtotal + flat_rate + tax

    # Create Order
    order = Order.objects.create(
        user=user,
        email=data.get("email"),
        newsletter_opt_in=data.get("newsletter_opt_in", False),
        country_region=data.get("country_region"),
        first_name=data.get("first_name"),
        last_name=data.get("last_name"),
        address=data.get("address"),
        city=data.get("city"),
        state=data.get("state"),
        pincode=data.get("pincode"),
        phone_number=data.get("phone_number"),
        save_address_for_future=data.get("save_address_for_future", False),
        payment_method=data.get("payment_method"),
        subtotal=subtotal,
        flat_rate=flat_rate,
        tax=tax,
        total=total
    )

    # Create OrderItems from CartItems
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price,
            age_group=item.age_group
        )

    # Clear cart
    # cart.items.all().delete()
    items_from_frontend = request.data.get("items", [])

    for item_data in items_from_frontend:
        try:
            cart_item = CartItem.objects.get(
            id=item_data["id"],
            cart=cart
            )
            cart_item.delete()
        except CartItem.DoesNotExist:
            pass

    return Response({
        "order_id": order.order_number,
        "total": str(total),
        "payment_method": order.payment_method
    })






@api_view(['GET'])
# @permission_classes([IsAuthenticated])
def track_order(request, order_number):
    try:
        order = Order.objects.get(order_number=order_number, user=request.user)

        data = {
            "order_number": order.order_number,
            "status": order.status,
            "total": order.total,
            "created_at": order.created_at,
            "payment_method": order.payment_method,   # ✅ ADD THIS LINE
            "items": [
                {
                    "name": item.product.name,
                    "quantity": item.quantity,
                    "price": item.price,
                    "image": request.build_absolute_uri(item.product.image.url)  # ✅ FIX
                }
                for item in order.items.all()
            ]
        }

        return Response(data)

    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=404)