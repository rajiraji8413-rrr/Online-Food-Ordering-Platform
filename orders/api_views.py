
from decimal import Decimal
import uuid

from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import status, viewsets, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser

from .models import (
    Category,
    FoodItem,
    Cart,
    CartItem,
    Order,
    OrderItem,
    Payment,
    CustomerProfile,
)

from .serializers import (
    CategorySerializer,
    FoodItemSerializer,
    CartSerializer,
    CartQuantitySerializer,
    OrderSerializer,
    OrderCreateSerializer,
)


# =====================================
# 1. CATEGORY API
# =====================================

class CategoryViewSet(viewsets.ModelViewSet):

    queryset = Category.objects.all().order_by('name')

    serializer_class = CategorySerializer

    def get_permissions(self):

        if self.action in [
            'create',
            'update',
            'partial_update',
            'destroy'
        ]:
            return [IsAdminUser()]

        return [AllowAny()]


# =====================================
# 2. FOOD ITEM API
# =====================================

class FoodItemViewSet(viewsets.ModelViewSet):

    queryset = FoodItem.objects.select_related(
        'category'
    ).all().order_by('-created_at')

    serializer_class = FoodItemSerializer

    filter_backends = [filters.SearchFilter]

    search_fields = [
        'name',
        'description',
        'category__name',
    ]

    def get_permissions(self):

        if self.action in [
            'create',
            'update',
            'partial_update',
            'destroy'
        ]:
            return [IsAdminUser()]

        return [AllowAny()]


# =====================================
# 3. CUSTOMER CART API
# =====================================

class CartAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        cart, created = Cart.objects.get_or_create(
            customer=request.user
        )

        cart = Cart.objects.prefetch_related(
            'items__food'
        ).get(id=cart.id)

        serializer = CartSerializer(cart)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


# =====================================
# 4. ADD FOOD TO CART API
# =====================================

class AddToCartAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, food_id):

        food = get_object_or_404(
            FoodItem,
            id=food_id,
            is_available=True
        )

        data = request.data.copy()

        if 'quantity' not in data:
            data['quantity'] = 1

        quantity_serializer = CartQuantitySerializer(
            data=data
        )

        if not quantity_serializer.is_valid():

            return Response(
                quantity_serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        quantity = quantity_serializer.validated_data['quantity']

        cart, created = Cart.objects.get_or_create(
            customer=request.user
        )

        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            food=food,
            defaults={
                'quantity': quantity
            }
        )

        if not item_created:

            new_quantity = cart_item.quantity + quantity

            if new_quantity > 99:

                return Response(
                    {
                        'error': 'Maximum cart quantity is 99.'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            cart_item.quantity = new_quantity

            cart_item.save()

        cart.refresh_from_db()

        return Response(
            {
                'message': f'{food.name} added to cart successfully.',
                'cart': CartSerializer(cart).data
            },
            status=status.HTTP_201_CREATED if item_created else status.HTTP_200_OK
        )


# =====================================
# 5. UPDATE OR REMOVE CART ITEM API
# =====================================

class CartItemDetailAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request, item_id):

        cart_item = get_object_or_404(
            CartItem,
            id=item_id,
            cart__customer=request.user
        )

        serializer = CartQuantitySerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item.quantity = serializer.validated_data['quantity']

        cart_item.save()

        return Response(
            {
                'message': 'Cart quantity updated successfully.',
                'cart_item': {
                    'id': cart_item.id,
                    'food_name': cart_item.food.name,
                    'quantity': cart_item.quantity,
                    'subtotal': cart_item.subtotal
                }
            },
            status=status.HTTP_200_OK
        )

    def delete(self, request, item_id):

        cart_item = get_object_or_404(
            CartItem,
            id=item_id,
            cart__customer=request.user
        )

        food_name = cart_item.food.name

        cart_item.delete()

        return Response(
            {
                'message': f'{food_name} removed from cart.'
            },
            status=status.HTTP_200_OK
        )


# =====================================
# 6. CUSTOMER ORDER API
# =====================================

class OrderListCreateAPIView(APIView):

    permission_classes = [IsAuthenticated]

    # VIEW CUSTOMER ORDERS
    def get(self, request):

        orders = Order.objects.filter(
            customer=request.user
        ).prefetch_related(
            'items'
        ).order_by('-created_at')

        serializer = OrderSerializer(
            orders,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    # PLACE ORDER THROUGH API
    def post(self, request):

        serializer = OrderCreateSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        delivery_address = serializer.validated_data[
            'delivery_address'
        ].strip()

        payment_method = serializer.validated_data[
            'payment_method'
        ]

        if not delivery_address:

            return Response(
                {
                    'error': 'Delivery address cannot be empty.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cart = Cart.objects.filter(
            customer=request.user
        ).first()

        if cart is None:

            return Response(
                {
                    'error': 'Your cart is empty.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_items = list(
            cart.items.select_related('food').all()
        )

        if not cart_items:

            return Response(
                {
                    'error': 'Add food items before placing an order.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        unavailable = [
            item.food.name
            for item in cart_items
            if not item.food.is_available
        ]

        if unavailable:

            return Response(
                {
                    'error': 'Some food items are unavailable.',
                    'food_items': unavailable
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_total = sum(
            (
                item.food.price * item.quantity
                for item in cart_items
            ),
            Decimal('0.00')
        )

        # CREATE ORDER AND PAYMENT
        with transaction.atomic():

            order = Order.objects.create(
                customer=request.user,
                total_amount=cart_total,
                delivery_address=delivery_address
            )

            # CREATE ORDER ITEMS
            for item in cart_items:

                OrderItem.objects.create(
                    order=order,
                    food=item.food,
                    food_name=item.food.name,
                    price=item.food.price,
                    quantity=item.quantity
                )

            # DEMO PAYMENT
            if payment_method == 'Online':

                payment_status = 'Paid'

                transaction_id = (
                    'DEMO-' +
                    uuid.uuid4().hex[:12].upper()
                )

            else:

                payment_status = 'Pending'

                transaction_id = ''

            Payment.objects.create(
                order=order,
                payment_method=payment_method,
                payment_status=payment_status,
                transaction_id=transaction_id
            )

            # UPDATE DELIVERY ADDRESS
            profile, created = CustomerProfile.objects.get_or_create(
                user=request.user
            )

            profile.address = delivery_address

            profile.save(
                update_fields=['address']
            )

            # CLEAR CART
            cart.items.all().delete()

        return Response(
            {
                'message': 'Order placed successfully.',
                'order': OrderSerializer(order).data,
                'payment_note': (
                    'Demo payment only. No real money was processed.'
                    if payment_method == 'Online'
                    else 'Cash on Delivery selected.'
                )
            },
            status=status.HTTP_201_CREATED
        )


# =====================================
# 7. CUSTOMER ORDER DETAIL API
# =====================================

class OrderDetailAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):

        order = get_object_or_404(
            Order.objects.prefetch_related('items'),
            id=order_id,
            customer=request.user
        )

        serializer = OrderSerializer(order)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
