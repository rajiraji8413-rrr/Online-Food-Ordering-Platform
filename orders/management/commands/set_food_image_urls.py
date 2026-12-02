
from django.core.management.base import BaseCommand
from orders.models import Category, FoodItem


class Command(BaseCommand):

    help = 'Automatically assign external image URLs to food records'

    def handle(self, *args, **kwargs):

        category_images = {
            'Pizza': 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?auto=format&fit=crop&w=900&q=80',

            'Burgers': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=900&q=80',

            'Biryani': 'https://images.unsplash.com/photo-1559528896-c5310744cce8?auto=format&fit=crop&w=900&q=80',

            'Pasta': 'https://images.unsplash.com/photo-1567608285969-48e4bbe0d399?auto=format&fit=crop&w=900&q=80',

            'Starters': 'https://images.unsplash.com/photo-1562967914-608f82629710?auto=format&fit=crop&w=900&q=80',

            'Drinks & Desserts': 'https://images.unsplash.com/photo-1572490122747-3968b75cc699?auto=format&fit=crop&w=900&q=80',
        }

        food_images = {
            'Margherita Pizza': 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?auto=format&fit=crop&w=900&q=80',

            'Farmhouse Pizza': 'https://images.unsplash.com/photo-1579751626657-72bc17010498?auto=format&fit=crop&w=900&q=80',

            'Chicken Burger': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=900&q=80',

            'Veg Burger': 'https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=900&q=80',

            'Chicken Biryani': 'https://images.pexels.com/photos/20642812/pexels-photo-20642812/free-photo-of-rice-with-chicken.jpeg?auto=compress&dpr=1&h=750&w=1260',

            'Veg Biryani': 'https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=900&q=80',

            'White Sauce Pasta': 'https://images.unsplash.com/photo-1645112411341-6c4fd023714a?auto=format&fit=crop&w=900&q=80',

            'Red Sauce Pasta': 'https://images.unsplash.com/photo-1473093295043-cdd812d0e601?auto=format&fit=crop&w=900&q=80',

            'French Fries': 'https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?auto=format&fit=crop&w=900&q=80',

            'Chicken Nuggets': 'https://images.unsplash.com/photo-1562967914-608f82629710?auto=format&fit=crop&w=900&q=80',

            'Chocolate Milkshake': 'https://images.unsplash.com/photo-1572490122747-3968b75cc699?auto=format&fit=crop&w=900&q=80',

            'Chocolate Brownie': 'https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=900&q=80',
        }

        category_count = 0
        food_count = 0

        # UPDATE CATEGORIES

        for name, url in category_images.items():

            category = Category.objects.filter(
                name=name
            ).first()

            if category:

                category.image_url = url
                category.save(update_fields=['image_url'])

                category_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Category updated: {name}'
                    )
                )

            else:

                self.stdout.write(
                    self.style.WARNING(
                        f'Category not found: {name}'
                    )
                )

        # UPDATE FOOD ITEMS

        for name, url in food_images.items():

            food = FoodItem.objects.filter(
                name=name
            ).first()

            if food:

                food.image_url = url
                food.save(update_fields=['image_url'])

                food_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Food image updated: {name}'
                    )
                )

            else:

                self.stdout.write(
                    self.style.WARNING(
                        f'Food not found: {name}'
                    )
                )

        self.stdout.write('')

        self.stdout.write(
            self.style.SUCCESS(
                f'Categories updated: {category_count}'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Food items updated: {food_count}'
            )
        )
