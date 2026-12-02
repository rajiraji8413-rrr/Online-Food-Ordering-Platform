
from decimal import Decimal

from django.core.management.base import BaseCommand
from orders.models import Category, FoodItem


class Command(BaseCommand):

    help = 'Add default food categories and food items'

    def handle(self, *args, **kwargs):

        # FOOD CATEGORIES
        categories = {
            'Pizza': 'Delicious Italian pizzas prepared with fresh ingredients and cheese.',
            'Burgers': 'Fresh and tasty burgers with delicious fillings and sauces.',
            'Biryani': 'Traditional Indian biryani prepared with aromatic spices.',
            'Pasta': 'Delicious Italian pasta with creamy and spicy sauces.',
            'Starters': 'Crispy and tasty snacks perfect for every occasion.',
            'Drinks & Desserts': 'Refreshing beverages and delicious sweet treats.',
        }

        category_objects = {}

        for name, description in categories.items():

            category, created = Category.objects.get_or_create(
                name=name,
                defaults={
                    'description': description
                }
            )

            # Add description if an existing category has none
            if not created and not category.description:
                category.description = description
                category.save()

            category_objects[name] = category

        self.stdout.write(
            self.style.SUCCESS('Food categories added successfully!')
        )


        # FOOD ITEMS
        foods = [

            # PIZZA
            {
                'name': 'Margherita Pizza',
                'category': 'Pizza',
                'description': 'Classic Italian pizza topped with fresh mozzarella cheese, tomato sauce and basil.',
                'price': '199.00',
            },

            {
                'name': 'Farmhouse Pizza',
                'category': 'Pizza',
                'description': 'Delicious pizza loaded with onion, capsicum, tomato, mushrooms and mozzarella cheese.',
                'price': '299.00',
            },


            # BURGERS
            {
                'name': 'Chicken Burger',
                'category': 'Burgers',
                'description': 'Juicy chicken patty served with fresh lettuce, cheese, tomato and special burger sauce.',
                'price': '179.00',
            },

            {
                'name': 'Veg Burger',
                'category': 'Burgers',
                'description': 'Crispy vegetable patty with fresh vegetables, cheese and delicious mayonnaise.',
                'price': '129.00',
            },


            # BIRYANI
            {
                'name': 'Chicken Biryani',
                'category': 'Biryani',
                'description': 'Aromatic basmati rice cooked with tender chicken, traditional Indian spices and herbs.',
                'price': '249.00',
            },

            {
                'name': 'Veg Biryani',
                'category': 'Biryani',
                'description': 'Flavourful basmati rice cooked with fresh vegetables and authentic biryani spices.',
                'price': '179.00',
            },


            # PASTA
            {
                'name': 'White Sauce Pasta',
                'category': 'Pasta',
                'description': 'Creamy Italian pasta prepared with white sauce, herbs, cheese and fresh vegetables.',
                'price': '199.00',
            },

            {
                'name': 'Red Sauce Pasta',
                'category': 'Pasta',
                'description': 'Italian pasta tossed in a rich tomato sauce with garlic, herbs and spices.',
                'price': '189.00',
            },


            # STARTERS
            {
                'name': 'French Fries',
                'category': 'Starters',
                'description': 'Golden crispy potato fries seasoned with salt and served with tomato ketchup.',
                'price': '99.00',
            },

            {
                'name': 'Chicken Nuggets',
                'category': 'Starters',
                'description': 'Crispy golden chicken nuggets served with a delicious dipping sauce.',
                'price': '159.00',
            },


            # DRINKS AND DESSERTS
            {
                'name': 'Chocolate Milkshake',
                'category': 'Drinks & Desserts',
                'description': 'Rich and creamy chocolate milkshake prepared with milk, chocolate and ice cream.',
                'price': '129.00',
            },

            {
                'name': 'Chocolate Brownie',
                'category': 'Drinks & Desserts',
                'description': 'Soft and fudgy chocolate brownie with a rich chocolate flavour.',
                'price': '149.00',
            },

        ]


        added_count = 0
        existing_count = 0

        for item in foods:

            food, created = FoodItem.objects.get_or_create(
                name=item['name'],
                category=category_objects[item['category']],
                defaults={
                    'description': item['description'],
                    'price': Decimal(item['price']),
                    'image': '',
                    'is_available': True,
                }
            )

            if created:
                added_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Added: {food.name}"
                    )
                )

            else:
                existing_count += 1

                self.stdout.write(
                    f"Already exists: {food.name}"
                )


        self.stdout.write('')
        self.stdout.write(
            self.style.SUCCESS(
                f'Food data setup completed! '
                f'{added_count} new items added, '
                f'{existing_count} already existed.'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Total categories: {Category.objects.count()}'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Total food items: {FoodItem.objects.count()}'
            )
        )
