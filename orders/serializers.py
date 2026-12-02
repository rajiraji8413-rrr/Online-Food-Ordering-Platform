
from decimal import Decimal

from rest_framework import serializers

from .models import (
    Category,
    FoodItem,
    Cart,
    CartItem,
    Order,
    OrderItem,
    Payment,
)


# =====================================
# 1. CATEGORY SERIALIZER
# =====================================

class CategorySerializer(serializers.ModelSerializer):

    class Meta:

        model = Category

        fields = [
            'id',
            'name',
            'description',
            'image',
            'image_url',
        ]

        read_only_fields = [
            'id',
        ]


# =====================================
# 2. FOOD ITEM SERIALIZER
# =====================================

class FoodItemSerializer(serializers.ModelSerializer):

    category_name = serializers.CharField(
        source='category.name',
        read_only=True
    )

    class Meta:

        model = FoodItem

        fields = [
            'id',
            'category',
            'category_name',
            'name',
            'description',
            'price',
            'image',
            'image_url',
            'is_available',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
        ]


# =====================================
# 3. CART ITEM SERIALIZER
# =====================================

class CartItemSerializer(serializers.ModelSerializer):

    food_name = serializers.CharField(
        source='food.name',
        read_only=True
    )

    food_price = serializers.DecimalField(
        source='food.price',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    image = serializers.ImageField(
        source='food.image',
        read_only=True
    )

    image_url = serializers.CharField(
        source='food.image_url',
        read_only=True
    )

    subtotal = serializers.ReadOnlyField()

    class Meta:

        model = CartItem

        fields = [
            'id',
            'food',
            'food_name',
            'food_price',
            'image',
            'image_url',
            'quantity',
            'subtotal',
        ]

        read_only_fields = fields


# =====================================
# 4. CART SERIALIZER
# =====================================

class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(
        many=True,
        read_only=True
    )

    total_items = serializers.SerializerMethodField()

    total_amount = serializers.SerializerMethodField()

    class Meta:

        model = Cart

        fields = [
            'id',
            'customer',
            'items',
            'total_items',
            'total_amount',
            'created_at',
        ]

        read_only_fields = fields

    def get_total_items(self, obj):

        return sum(
            item.quantity
            for item in obj.items.all()
        )

    def get_total_amount(self, obj):

        return sum(
            (
                item.subtotal
                for item in obj.items.all()
            ),
            Decimal('0.00')
        )


# =====================================
# 5. ORDER ITEM SERIALIZER
# =====================================

class OrderItemSerializer(serializers.ModelSerializer):

    subtotal = serializers.SerializerMethodField()

    class Meta:

        model = OrderItem

        fields = [
            'id',
            'food',
            'food_name',
            'price',
            'quantity',
            'subtotal',
        ]

    def get_subtotal(self, obj):

        return obj.price * obj.quantity


# =====================================
# 6. PAYMENT SERIALIZER
# =====================================

class PaymentSerializer(serializers.ModelSerializer):

    payment_method_display = serializers.CharField(
        source='get_payment_method_display',
        read_only=True
    )

    class Meta:

        model = Payment

        fields = [
            'id',
            'payment_method',
            'payment_method_display',
            'payment_status',
            'transaction_id',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
        ]


# =====================================
# 7. ORDER SERIALIZER
# =====================================

class OrderSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source='customer.username',
        read_only=True
    )

    items = OrderItemSerializer(
        many=True,
        read_only=True
    )

    payment = serializers.SerializerMethodField()

    class Meta:

        model = Order

        fields = [
            'id',
            'customer',
            'customer_name',
            'total_amount',
            'delivery_address',
            'status',
            'items',
            'payment',
            'created_at',
        ]

        read_only_fields = fields

    def get_payment(self, obj):

        try:

            payment = obj.payment

            return PaymentSerializer(payment).data

        except Payment.DoesNotExist:

            return None


# =====================================
# 8. CART QUANTITY SERIALIZER
# =====================================

class CartQuantitySerializer(serializers.Serializer):

    quantity = serializers.IntegerField(
        min_value=1,
        max_value=99
    )


# =====================================
# 9. ORDER CREATE SERIALIZER
# =====================================

class OrderCreateSerializer(serializers.Serializer):

    delivery_address = serializers.CharField(
        required=True,
        allow_blank=False
    )

    payment_method = serializers.ChoiceField(
        choices=Payment.PAYMENT_CHOICES,
        default='COD'
    )

    def validate_delivery_address(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                'Delivery address cannot be empty.'
            )

        return value
