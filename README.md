
# 🍔 Foodie – Online Food Ordering Platform

## Project Overview

Foodie is a web-based Online Food Ordering Platform developed using Python, Django and Django REST Framework.

Customers can browse food categories, explore food items, add products to their shopping cart, place orders and track their order status.

Administrators can manage food items, categories, customer orders and platform information through an admin dashboard.

## Technologies Used

- Python
- Django
- Django REST Framework
- SQLite
- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Pillow

## Features

### Customer Features
1. Customer Registration and Login
2. Food Categories
3. Food Menu with Images
4. Food Search
5. Food Details
6. Add to Cart
7. Update and Remove Cart Items
8. Checkout and Order Placement
9. Order History
10. Order Status Tracking
11. Customer Profile Management

### Admin Features
12. Admin Dashboard
13. Food Item Management
14. Order Management

### Payment and API Features
15. Payment Management with Cash on Delivery and Simulated Online Payment
16. REST API Development

## REST API Endpoints

| API | Endpoint |
|---|---|
| Categories | `/api/categories/` |
| Food Items | `/api/foods/` |
| Food Search | `/api/foods/?search=burger` |
| Customer Cart | `/api/cart/` |
| Add to Cart | `/api/cart/add/<food_id>/` |
| Update Cart | `/api/cart/items/<item_id>/` |
| Customer Orders | `/api/orders/` |
| Order Details | `/api/orders/<order_id>/` |

Cart and order APIs require customer authentication. Food and category modifications require administrator permissions.

## Project Structure

```text
Online Food Ordering Platform/
│
├── food_project/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── orders/
│   ├── migrations/
│   ├── management/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── admin.py
│   ├── serializers.py
│   ├── api_views.py
│   └── api_urls.py
│
├── templates/
│   └── orders/
│
├── static/
│   └── css/
│       └── style.css
│
├── media/
├── requirements.txt
├── .gitignore
├── README.md
└── manage.py
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd Online-Food-Ordering-Platform
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows:

```powershell
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Create Admin Account

```bash
python manage.py createsuperuser
```

### 8. Add Sample Food Data

```bash
python manage.py seed_food
```

### 9. Configure External Food Image URLs

```bash
python manage.py set_food_image_urls
```

### 10. Run Development Server

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Important Notes

- The project uses SQLite as its development database.
- Food photographs are loaded through external image URLs.
- Online payment is simulated for demonstration only.
- No real payment gateway is connected.
- Order tracking uses administrator-updated order statuses, not live GPS tracking.
- The included settings are for local development and must be secured before deployment.

## Developed Using

Python | Django | Django REST Framework | SQLite | Bootstrap 5
