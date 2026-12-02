
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .api_views import (
    CategoryViewSet,
    FoodItemViewSet,
    CartAPIView,
    AddToCartAPIView,
    CartItemDetailAPIView,
    OrderListCreateAPIView,
    OrderDetailAPIView,
)


# API ROUTER

router = DefaultRouter()

router.register(
    'categories',
    CategoryViewSet,
    basename='api-categories'
)

router.register(
    'foods',
    FoodItemViewSet,
    basename='api-foods'
)


urlpatterns = [

    # Category and Food APIs
    path('', include(router.urls)),

    # Shopping Cart API
    path(
        'cart/',
        CartAPIView.as_view(),
        name='api-cart'
    ),

    path(
        'cart/add/<int:food_id>/',
        AddToCartAPIView.as_view(),
        name='api-add-to-cart'
    ),

    path(
        'cart/items/<int:item_id>/',
        CartItemDetailAPIView.as_view(),
        name='api-cart-item'
    ),

    # Customer Order APIs
    path(
        'orders/',
        OrderListCreateAPIView.as_view(),
        name='api-orders'
    ),

    path(
        'orders/<int:order_id>/',
        OrderDetailAPIView.as_view(),
        name='api-order-detail'
    ),

]
