from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from store.models import Category, Product


SAMPLE_PRODUCTS = [
    {
        'name': 'iPhone 17 Pro (256GB, Cosmic Orange)',
        'category': 'Smartphones',
        'price': Decimal('134900.00'),
        'stock': 8,
        'image': 'products/iphone-card-40-17pro-202509_FMT_WHH.jpg',
        'description': (
            'Aerospace-grade chassis, pro-level triple camera system with 5x optical zoom, '
            'all-day battery life, and an ultra-bright 120Hz ProMotion OLED display.'
        ),
    },
    {
        'name': 'Galaxy S25 5G (256GB, Navy Blue)',
        'category': 'Smartphones',
        'price': Decimal('74999.00'),
        'stock': 12,
        'image': 'products/images_1.jpg',
        'description': (
            'Sleek aluminum frame paired with a vivid AMOLED 2X display, next-gen flagship '
            'processor, crisp triple rear camera array, and fast wireless charging.'
        ),
    },
    {
        'name': 'OPPO Find X8 Pro (512GB, Crimson)',
        'category': 'Smartphones',
        'price': Decimal('64999.00'),
        'stock': 3,
        'image': 'products/images_2.jpg',
        'description': (
            'Studio-tuned dual-periscope camera system, curved edge-to-edge display, '
            'ultra-fast charging, and a refined satin crimson finish.'
        ),
    },
    {
        'name': 'Studio ANC Wireless Headphones',
        'category': 'Audio',
        'price': Decimal('14999.00'),
        'stock': 15,
        'image': '',
        'description': (
            'Active noise cancellation with transparency mode, 40-hour battery life, '
            'multipoint Bluetooth pairing, and plush memory-foam ear cushions.'
        ),
    },
    {
        'name': 'Pulse True Wireless Earbuds',
        'category': 'Audio',
        'price': Decimal('3499.00'),
        'stock': 24,
        'image': '',
        'description': (
            'Compact pocket-friendly earbuds featuring deep punchy bass, clear ENC calls, '
            'IPX5 sweat resistance, and USB-C fast charging case.'
        ),
    },
    {
        'name': 'UltraBook Air 14" Laptop',
        'category': 'Laptops',
        'price': Decimal('89990.00'),
        'stock': 4,
        'image': '',
        'description': (
            'Featherweight aluminum laptop with 14-inch QHD+ display, 16GB unified memory, '
            '512GB NVMe SSD, backlit keyboard, and up to 18 hours of battery life.'
        ),
    },
    {
        'name': 'Chrono Fit Smartwatch Series 5',
        'category': 'Wearables',
        'price': Decimal('8999.00'),
        'stock': 9,
        'image': '',
        'description': (
            'Always-on AMOLED watch face, heart-rate and SpO2 tracking, built-in GPS, '
            'sleep insights, and 7-day battery endurance with 5ATM water resistance.'
        ),
    },
    {
        'name': '65W GaN Fast Charger & Braided Cable',
        'category': 'Accessories',
        'price': Decimal('1999.00'),
        'stock': 0,
        'image': '',
        'description': (
            'Compact dual USB-C gallium nitride wall adapter capable of charging phones, '
            'tablets, and ultrabooks simultaneously with built-in surge protection.'
        ),
    },
]


class Command(BaseCommand):
    help = 'Seed the store with sample categories and products (idempotent).'

    def handle(self, *args, **options):
        created_categories = 0
        created_products = 0

        for data in SAMPLE_PRODUCTS:
            category, cat_created = Category.objects.get_or_create(name=data['category'])
            if cat_created:
                created_categories += 1

            image_path = data['image']
            if image_path and not (Path(settings.MEDIA_ROOT) / image_path).exists():
                image_path = ''

            _, prod_created = Product.objects.get_or_create(
                name=data['name'],
                defaults={
                    'category': category,
                    'price': data['price'],
                    'stock': data['stock'],
                    'description': data['description'],
                    'image': image_path,
                },
            )
            if prod_created:
                created_products += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed complete: {created_categories} categories created, '
                f'{created_products} products created.'
            )
        )
