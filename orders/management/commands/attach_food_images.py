
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from orders.models import FoodItem


class Command(BaseCommand):

    help = 'Attach downloaded images to food items'

    def handle(self, *args, **kwargs):

        image_folder = Path(settings.MEDIA_ROOT) / 'foods'

        food_images = {
            'Margherita Pizza': 'margherita.jpg',
            'Farmhouse Pizza': 'farmhouse.jpg',
            'Chicken Burger': 'chicken_burger.jpg',
            'Veg Burger': 'veg_burger.jpg',
            'Chicken Biryani': 'chicken_biryani.jpg',
            'Veg Biryani': 'veg_biryani.jpg',
            'White Sauce Pasta': 'white_pasta.jpg',
            'Red Sauce Pasta': 'red_pasta.jpg',
            'French Fries': 'french_fries.jpg',
            'Chicken Nuggets': 'chicken_nuggets.jpg',
            'Chocolate Milkshake': 'chocolate_milkshake.jpg',
            'Chocolate Brownie': 'chocolate_brownie.jpg',
        }

        success_count = 0

        for food_name, image_name in food_images.items():

            image_path = image_folder / image_name

            if not image_path.is_file():

                self.stdout.write(
                    self.style.WARNING(
                        f'Image missing: {image_name}'
                    )
                )

                continue

            food = FoodItem.objects.filter(
                name=food_name
            ).first()

            if not food:

                self.stdout.write(
                    self.style.WARNING(
                        f'Food item not found: {food_name}'
                    )
                )

                continue

            food.image = f'foods/{image_name}'

            food.save(update_fields=['image'])

            success_count += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f'Image attached: {food_name}'
                )
            )

        self.stdout.write('')

        self.stdout.write(
            self.style.SUCCESS(
                f'{success_count} food images attached successfully.'
            )
        )
