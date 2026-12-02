
from django.urls import path
from . import views


urlpatterns = [

    # Homepage
    path('', views.home, name='home'),

    # Customer Authentication
    path('register/', views.register, name='register'),
    path('login/', views.customer_login, name='customer_login'),
    path('logout/', views.customer_logout, name='customer_logout'),

    # Customer Profile
    path(
        'profile/',
        views.customer_profile,
        name='customer_profile'
    ),

    # Food Details
    path(
        'food/<int:food_id>/',
        views.food_detail,
        name='food_detail'
    ),

    # Shopping Cart
    path('cart/', views.view_cart, name='cart'),

    path(
        'cart/add/<int:food_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),

    path(
        'cart/update/<int:item_id>/',
        views.update_cart_item,
        name='update_cart_item'
    ),

    path(
        'cart/remove/<int:item_id>/',
        views.remove_cart_item,
        name='remove_cart_item'
    ),

    # Checkout
    path('checkout/', views.checkout, name='checkout'),

    # Order Success
    path(
        'order-success/<int:order_id>/',
        views.order_success,
        name='order_success'
    ),

    # Order History
    path(
        'orders/',
        views.order_history,
        name='order_history'
    ),

    # Order Tracking
    path(
        'orders/<int:order_id>/',
        views.order_tracking,
        name='order_tracking'
    ),

    # Admin Dashboard
    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    # Admin Order Management
    path(
        'admin-orders/',
        views.admin_orders,
        name='admin_orders'
    ),

    path(
        'admin-orders/<int:order_id>/update/',
        views.update_order_status,
        name='update_order_status'
    ),

]
