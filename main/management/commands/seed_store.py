from django.core.management.base import BaseCommand
from main.models import Category, Product, ProductImage, ProductReview


class Command(BaseCommand):
    help = "Seed initial Kenyan adult wellness categories, products, and reviews."

    def handle(self, *args, **options):
        categories_data = [
            {
                "name": "Vibrators",
                "slug": "vibrators",
                "tagline": "Whisper-quiet clitoral & dual-stimulation icons.",
                "display_order": 1,
            },
            {
                "name": "Couples Toys",
                "slug": "couples-toys",
                "tagline": "Hands-free & app-connected pleasure for two.",
                "display_order": 2,
            },
            {
                "name": "Lubes & Care",
                "slug": "lubes-care",
                "tagline": "pH-balanced water-based serums & toy cleaners.",
                "display_order": 3,
            },
            {
                "name": "Luxury Essentials",
                "slug": "luxury-essentials",
                "tagline": "Ergonomic wands & body-safe silicone classics.",
                "display_order": 4,
            },
        ]

        categories = {}
        for item in categories_data:
            cat, _ = Category.objects.update_or_create(
                slug=item["slug"], defaults=item
            )
            categories[item["slug"]] = cat

        products_data = [
            {
                "name": "Sora Air-Pulse Rose",
                "slug": "sora-air-pulse-rose",
                "sku": "STY-PULSE-01",
                "category": categories["vibrators"],
                "brand": "Sety Studio",
                "short_tagline": "Touchless air-pulse clitoral stimulator with 10 whisper-quiet levels.",
                "description": (
                    "Designed for effortless, fast-acting pleasure without direct friction. "
                    "Crafted from velvety medical-grade silicone, Sora uses gentle rhythmic air waves "
                    "to build intense, natural climaxes in minutes—while staying quieter than a soft whisper."
                ),
                "price_kes": 5800,
                "compare_at_price_kes": 7200,
                "stock_quantity": 3,
                "material": Product.MaterialChoice.MEDICAL_SILICONE,
                "power_source": Product.PowerSourceChoice.MAGNETIC_USB,
                "waterproof_rating": Product.WaterproofChoice.IPX7,
                "noise_level": Product.NoiseLevelChoice.WHISPER,
                "vibration_modes": "10 air-pulse intensities",
                "dimensions_cm": "9.2 cm × 5.4 cm",
                "available_colors": "Midnight Plum, Blush Rose",
                "primary_image": "main/images/product-pulse.svg",
                "rating": 4.92,
                "review_count": 48,
                "is_featured": True,
                "is_bestseller": True,
            },
            {
                "name": "Zuri Dual Rabbit",
                "slug": "zuri-dual-rabbit",
                "sku": "STY-RABBIT-02",
                "category": categories["vibrators"],
                "brand": "Sety Studio",
                "short_tagline": "Simultaneous G-spot & clitoral stimulation with flexible silicone ears.",
                "description": (
                    "Engineered with two independent motors so you can customize internal rumble "
                    "and external flutter at the same time. Flexible, body-contouring silicone warms "
                    "to your skin within seconds."
                ),
                "price_kes": 7500,
                "compare_at_price_kes": 8900,
                "stock_quantity": 9,
                "material": Product.MaterialChoice.MEDICAL_SILICONE,
                "power_source": Product.PowerSourceChoice.MAGNETIC_USB,
                "waterproof_rating": Product.WaterproofChoice.IPX7,
                "noise_level": Product.NoiseLevelChoice.WHISPER,
                "vibration_modes": "7 patterns × 5 speeds",
                "dimensions_cm": "19.5 cm × 3.5 cm",
                "insertable_length_cm": "12.0 cm",
                "available_colors": "Obsidian Plum, Dusty Rose",
                "primary_image": "main/images/product-rabbit.svg",
                "rating": 4.88,
                "review_count": 34,
                "is_featured": True,
                "is_bestseller": True,
            },
            {
                "name": "Kili Couples C-Ring",
                "slug": "kili-couples-c-ring",
                "sku": "STY-COUPLE-03",
                "category": categories["couples-toys"],
                "brand": "Sety Studio",
                "short_tagline": "Wearable U-shaped couples vibrator for shared intimacy.",
                "description": (
                    "Ultra-slim wearable stimulator worn during penetrative sex to deliver deep, "
                    "rumbly vibrations to both partners simultaneously. Includes wireless remote control."
                ),
                "price_kes": 6900,
                "compare_at_price_kes": None,
                "stock_quantity": 12,
                "material": Product.MaterialChoice.MEDICAL_SILICONE,
                "power_source": Product.PowerSourceChoice.USB_RECHARGEABLE,
                "waterproof_rating": Product.WaterproofChoice.IPX7,
                "noise_level": Product.NoiseLevelChoice.WHISPER,
                "vibration_modes": "10 remote-controlled modes",
                "dimensions_cm": "8.4 cm × 4.2 cm",
                "available_colors": "Midnight Plum",
                "primary_image": "main/images/product-couples.svg",
                "rating": 4.85,
                "review_count": 21,
                "is_featured": True,
                "is_new_arrival": True,
            },
            {
                "name": "Silk Aloe Water-Based Serum",
                "slug": "silk-aloe-water-based-serum",
                "sku": "STY-LUBE-04",
                "category": categories["lubes-care"],
                "brand": "Sety Botanicals",
                "short_tagline": "pH-balanced, paraben-free glide safe for all silicone toys & condoms.",
                "description": (
                    "Formulated with organic aloe vera and zero glycerin or parabens. "
                    "Long-lasting, non-sticky, and washes off effortlessly with warm water."
                ),
                "price_kes": 2200,
                "compare_at_price_kes": 2600,
                "stock_quantity": 25,
                "material": Product.MaterialChoice.WATER_BASED,
                "power_source": Product.PowerSourceChoice.MANUAL,
                "waterproof_rating": Product.WaterproofChoice.SPLASHPROOF,
                "noise_level": Product.NoiseLevelChoice.SILENT,
                "dimensions_cm": "150 ml pump bottle",
                "available_colors": "Clear",
                "primary_image": "main/images/product-serum.svg",
                "rating": 4.95,
                "review_count": 62,
                "is_bestseller": True,
            },
        ]

        for pdata in products_data:
            product, created = Product.objects.update_or_create(
                slug=pdata["slug"], defaults=pdata
            )
            if created:
                ProductImage.objects.create(
                    product=product,
                    image_url=pdata["primary_image"],
                    alt_text=f"{product.name} alternate view",
                    display_order=1,
                )
                ProductReview.objects.create(
                    product=product,
                    reviewer_name="Amina M. — Kilimani, Nairobi",
                    rating=5,
                    title="Arrived in 2 hours in a completely plain box",
                    comment="Honestly the discreetness gave me peace of mind. Quality is amazing and super quiet.",
                    verified_purchase=True,
                )

        self.stdout.write(self.style.SUCCESS("Seeded Sety Kenya store successfully."))
