
from decimal import Decimal
import uuid

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import Q, Sum
from django.contrib.auth.models import User
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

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

from .forms import (
    CustomerDetailsForm,
    CustomerProfileForm,
)


# ==========================================
# 1. HOME PAGE
# ==========================================

def home(request):

    categories = Category.objects.all()

    foods = FoodItem.objects.filter(
        is_available=True
    ).select_related('category')

    search_query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()

    # FOOD SEARCH
    if search_query:

        foods = foods.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    # CATEGORY FILTER
    if category_id.isdigit():

        foods = foods.filter(
            category_id=int(category_id)
        )

    # CUSTOMER CART COUNT
    cart_count = 0

    if request.user.is_authenticated:

        customer_cart = Cart.objects.filter(
            customer=request.user
        ).first()

        if customer_cart:

            cart_count = sum(
                item.quantity
                for item in customer_cart.items.all()
            )

    context = {
        'categories': categories,
        'foods': foods,
        'search_query': search_query,
        'selected_category': category_id,
        'cart_count': cart_count,
    }

    return render(
        request,
        'orders/home.html',
        context
    )


# ==========================================
# 2. CUSTOMER REGISTRATION
# ==========================================

def register(request):

    if request.user.is_authenticated:

        return redirect('home')

    form = UserCreationForm()

    for field in form.fields.values():

        field.widget.attrs.update({
            'class': 'form-control'
        })

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        for field in form.fields.values():

            field.widget.attrs.update({
                'class': 'form-control'
            })

        if form.is_valid():

            user = form.save(commit=False)

            user.email = request.POST.get(
                'email',
                ''
            ).strip()

            user.save()

            CustomerProfile.objects.get_or_create(
                user=user
            )

            login(request, user)

            messages.success(
                request,
                'Registration successful! Welcome to Foodie.'
            )

            return redirect('home')

    return render(
        request,
        'orders/register.html',
        {
            'form': form
        }
    )


# ==========================================
# 3. CUSTOMER LOGIN
# ==========================================

def customer_login(request):

    if request.user.is_authenticated:

        return redirect('home')

    next_url = request.GET.get('next', '')

    if request.method == 'POST':

        username = request.POST.get(
            'username',
            ''
        ).strip()

        password = request.POST.get(
            'password',
            ''
        )

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                f'Welcome back, {user.username}!'
            )

            next_url = request.POST.get('next', '')

            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure()
            ):

                return redirect(next_url)

            return redirect('home')

        messages.error(
            request,
            'Invalid username or password.'
        )

    return render(
        request,
        'orders/login.html',
        {
            'next': next_url
        }
    )


# ==========================================
# 4. CUSTOMER LOGOUT
# ==========================================

@require_POST
def customer_logout(request):

    logout(request)

    messages.success(
        request,
        'You have logged out successfully.'
    )

    return redirect('home')


# ==========================================
# 5. ADD FOOD TO CART
# ==========================================

@login_required(login_url='customer_login')
@require_POST
def add_to_cart(request, food_id):

    food = get_object_or_404(
        FoodItem,
        id=food_id,
        is_available=True
    )

    customer_cart, created = Cart.objects.get_or_create(
        customer=request.user
    )

    cart_item, item_created = CartItem.objects.get_or_create(
        cart=customer_cart,
        food=food,
        defaults={
            'quantity': 1
        }
    )

    if not item_created:

        if cart_item.quantity >= 99:

            messages.warning(
                request,
                'Maximum quantity of 99 reached.'
            )

            return redirect('home')

        cart_item.quantity += 1

        cart_item.save()

    messages.success(
        request,
        f'{food.name} added to your cart successfully!'
    )

    return redirect('home')


# ==========================================
# 6. VIEW SHOPPING CART
# ==========================================

@login_required(login_url='customer_login')
def view_cart(request):

    customer_cart, created = Cart.objects.get_or_create(
        customer=request.user
    )

    cart_items = customer_cart.items.select_related(
        'food',
        'food__category'
    )

    cart_total = sum(
        (
            item.food.price * item.quantity
            for item in cart_items
        ),
        Decimal('0.00')
    )

    cart_count = sum(
        item.quantity
        for item in cart_items
    )

    context = {
        'cart': customer_cart,
        'cart_items': cart_items,
        'cart_total': cart_total,
        'cart_count': cart_count,
    }

    return render(
        request,
        'orders/cart.html',
        context
    )


# ==========================================
# 7. UPDATE CART ITEM
# ==========================================

@login_required(login_url='customer_login')
@require_POST
def update_cart_item(request, item_id):

    cart_item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__customer=request.user
    )

    try:

        quantity = int(
            request.POST.get(
                'quantity',
                '1'
            )
        )

    except (ValueError, TypeError):

        messages.error(
            request,
            'Please enter a valid quantity.'
        )

        return redirect('cart')

    if quantity < 1 or quantity > 99:

        messages.error(
            request,
            'Quantity must be between 1 and 99.'
        )

        return redirect('cart')

    cart_item.quantity = quantity

    cart_item.save()

    messages.success(
        request,
        'Cart quantity updated successfully.'
    )

    return redirect('cart')


# ==========================================
# 8. REMOVE CART ITEM
# ==========================================

@login_required(login_url='customer_login')
@require_POST
def remove_cart_item(request, item_id):

    cart_item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__customer=request.user
    )

    food_name = cart_item.food.name

    cart_item.delete()

    messages.success(
        request,
        f'{food_name} removed from your cart.'
    )

    return redirect('cart')


# ==========================================
# 9. CHECKOUT PAGE
# ==========================================

@login_required(login_url='customer_login')
def checkout(request):

    customer_cart = Cart.objects.filter(
        customer=request.user
    ).first()

    if customer_cart is None:

        messages.warning(
            request,
            'Your cart is empty.'
        )

        return redirect('cart')

    cart_items = list(
        customer_cart.items.select_related(
            'food'
        ).all()
    )

    if not cart_items:

        messages.warning(
            request,
            'Please add food items before checkout.'
        )

        return redirect('cart')

    cart_total = sum(
        (
            item.food.price * item.quantity
            for item in cart_items
        ),
        Decimal('0.00')
    )

    profile, created = CustomerProfile.objects.get_or_create(
        user=request.user
    )

    error = ''

    delivery_address = profile.address

    payment_method = 'COD'

    if request.method == 'POST':

        delivery_address = request.POST.get(
            'delivery_address',
            ''
        ).strip()

        payment_method = request.POST.get(
            'payment_method',
            'COD'
        )

        valid_methods = dict(
            Payment.PAYMENT_CHOICES
        )

        if not delivery_address:

            error = 'Please enter your delivery address.'

        elif payment_method not in valid_methods:

            error = 'Please select a valid payment method.'

        elif any(
            not item.food.is_available
            for item in cart_items
        ):

            error = 'Some food items are no longer available. Please update your cart.'

        else:

            # CREATE ORDER AND PAYMENT ATOMICALLY

            with transaction.atomic():

                order = Order.objects.create(
                    customer=request.user,
                    total_amount=cart_total,
                    delivery_address=delivery_address
                )

                # SAVE ORDER ITEMS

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

                # SAVE CUSTOMER DELIVERY ADDRESS

                profile.address = delivery_address

                profile.save(
                    update_fields=['address']
                )

                # CLEAR CART AFTER SUCCESSFUL ORDER

                customer_cart.items.all().delete()

            messages.success(
                request,
                'Your order has been placed successfully!'
            )

            return redirect(
                'order_success',
                order_id=order.id
            )

    context = {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'delivery_address': delivery_address,
        'payment_method': payment_method,
        'error': error,
    }

    return render(
        request,
        'orders/checkout.html',
        context
    )


# ==========================================
# 10. ORDER SUCCESS PAGE
# ==========================================

@login_required(login_url='customer_login')
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user
    )

    payment = order.payment

    context = {
        'order': order,
        'payment': payment,
    }

    return render(
        request,
        'orders/order_success.html',
        context
    )


# ==========================================
# 11. CUSTOMER PROFILE MANAGEMENT
# ==========================================

@login_required(login_url='customer_login')
def customer_profile(request):

    profile, created = CustomerProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        details_form = CustomerDetailsForm(
            request.POST
        )

        profile_form = CustomerProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if (
            details_form.is_valid()
            and profile_form.is_valid()
        ):

            # UPDATE CUSTOMER FIRST NAME

            request.user.first_name = (
                details_form.cleaned_data['first_name']
            )

            # UPDATE CUSTOMER LAST NAME

            request.user.last_name = (
                details_form.cleaned_data['last_name']
            )

            # UPDATE CUSTOMER EMAIL

            request.user.email = (
                details_form.cleaned_data['email']
            )

            request.user.save(
                update_fields=[
                    'first_name',
                    'last_name',
                    'email'
                ]
            )

            # UPDATE CUSTOMER PROFILE

            profile_form.save()

            messages.success(
                request,
                'Your profile has been updated successfully!'
            )

            return redirect('customer_profile')

        messages.error(
            request,
            'Please correct the errors in the form.'
        )

    else:

        details_form = CustomerDetailsForm(
            initial={
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
            }
        )

        profile_form = CustomerProfileForm(
            instance=profile
        )

    context = {
        'profile': profile,
        'details_form': details_form,
        'profile_form': profile_form,
    }

    return render(
        request,
        'orders/profile.html',
        context
    )


# ==========================================
# 12. CUSTOMER ORDER HISTORY
# ==========================================

@login_required(login_url='customer_login')
def order_history(request):

    orders = Order.objects.filter(
        customer=request.user
    ).order_by(
        '-created_at'
    ).prefetch_related(
        'items'
    )

    context = {
        'orders': orders,
    }

    return render(
        request,
        'orders/order_history.html',
        context
    )


# ==========================================
# 13. ORDER TRACKING
# ==========================================

@login_required(login_url='customer_login')
def order_tracking(request, order_id):

    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        id=order_id,
        customer=request.user
    )

    tracking_steps = [
        'Pending',
        'Confirmed',
        'Preparing',
        'Out for Delivery',
        'Delivered',
    ]

    if order.status in tracking_steps:

        current_index = tracking_steps.index(
            order.status
        )

    else:

        current_index = -1

    context = {
        'order': order,
        'tracking_steps': tracking_steps,
        'current_index': current_index,
    }

    return render(
        request,
        'orders/order_tracking.html',
        context
    )

# ==========================================
# 14. FOOD DETAILS PAGE
# ==========================================

def food_detail(request, food_id):

    food = get_object_or_404(
        FoodItem.objects.select_related('category'),
        id=food_id
    )

    related_foods = FoodItem.objects.filter(
        category=food.category,
        is_available=True
    ).exclude(
        id=food.id
    )[:4]

    cart_count = 0

    if request.user.is_authenticated:

        customer_cart = Cart.objects.filter(
            customer=request.user
        ).first()

        if customer_cart:

            cart_count = sum(
                item.quantity
                for item in customer_cart.items.all()
            )

    context = {
        'food': food,
        'related_foods': related_foods,
        'cart_count': cart_count,
    }

    return render(
        request,
        'orders/food_detail.html',
        context
    )

# ==========================================
# 15. ADMIN DASHBOARD
# ==========================================

@login_required(login_url='customer_login')
def admin_dashboard(request):

    if not request.user.is_staff:
        messages.error(
            request,
            'You are not authorized to access the admin dashboard.'
        )
        return redirect('home')

    total_customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    total_food_items = FoodItem.objects.count()

    total_categories = Category.objects.count()

    total_orders = Order.objects.count()

    pending_orders = Order.objects.filter(
        status='Pending'
    ).count()

    paid_revenue = Payment.objects.filter(
        payment_status='Paid'
    ).aggregate(
        total=Sum('order__total_amount')
    )['total'] or Decimal('0.00')

    recent_orders = Order.objects.select_related(
        'customer'
    ).order_by(
        '-created_at'
    )[:10]

    context = {
        'total_customers': total_customers,
        'total_food_items': total_food_items,
        'total_categories': total_categories,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'paid_revenue': paid_revenue,
        'recent_orders': recent_orders,
    }

    return render(
        request,
        'orders/admin_dashboard.html',
        context
    )


# ==========================================
# 16. ADMIN ORDER MANAGEMENT
# ==========================================

@login_required(login_url='customer_login')
def admin_orders(request):

    if not request.user.is_staff:
        messages.error(
            request,
            'You are not authorized to manage orders.'
        )
        return redirect('home')

    orders = Order.objects.select_related(
        'customer'
    ).order_by('-created_at')

    search_query = request.GET.get('q', '').strip()

    status_filter = request.GET.get('status', '').strip()

    # SEARCH ORDERS
    if search_query:

        search_filter = (
            Q(customer__username__icontains=search_query) |
            Q(delivery_address__icontains=search_query)
        )

        if search_query.isdigit():
            search_filter |= Q(id=int(search_query))

        orders = orders.filter(search_filter)

    # FILTER BY ORDER STATUS
    valid_statuses = dict(Order.STATUS_CHOICES)

    if status_filter in valid_statuses:
        orders = orders.filter(status=status_filter)
    else:
        status_filter = ''

    context = {
        'orders': orders,
        'search_query': search_query,
        'status_filter': status_filter,
        'status_choices': Order.STATUS_CHOICES,
    }

    return render(
        request,
        'orders/admin_orders.html',
        context
    )


# ==========================================
# 17. UPDATE ORDER STATUS BY ADMIN
# ==========================================

@login_required(login_url='customer_login')
@require_POST
def update_order_status(request, order_id):

    if not request.user.is_staff:
        messages.error(
            request,
            'You are not authorized to update orders.'
        )
        return redirect('home')

    order = get_object_or_404(
        Order,
        id=order_id
    )

    new_status = request.POST.get('status', '')

    valid_statuses = dict(Order.STATUS_CHOICES)

    if new_status not in valid_statuses:

        messages.error(
            request,
            'Please select a valid order status.'
        )

        return redirect('admin_orders')

    order.status = new_status

    order.save(update_fields=['status'])

    messages.success(
        request,
        f'Order #{order.id} status updated to {new_status}.'
    )

    return redirect('admin_orders')

