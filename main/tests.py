import json

from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import Category, Order, Product


class StorefrontViewsTest(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(
            name="Vibrators",
            slug="vibrators",
            tagline="Whisper-quiet essentials.",
        )
        self.product = Product.objects.create(
            name="Sora Air-Pulse Rose",
            slug="sora-air-pulse-rose",
            sku="TEST-001",
            category=self.cat,
            short_tagline="Touchless air-pulse stimulator.",
            description="Medical-grade silicone.",
            price_kes=5800,
            compare_at_price_kes=7200,
            stock_quantity=3,
            primary_image="main/images/product-pulse.svg",
            is_bestseller=True,
        )

    def test_home_page_renders(self):
        response = self.client.get(reverse("main:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sora Air-Pulse Rose")
        self.assertContains(response, "KES 5,800")

    def test_shop_page_renders_and_filters(self):
        response = self.client.get(reverse("main:shop"), {"category": "vibrators"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sora Air-Pulse Rose")

        empty_resp = self.client.get(reverse("main:shop"), {"q": "nonexistent-xyz"})
        self.assertEqual(empty_resp.status_code, 200)
        self.assertContains(empty_resp, "No matching essentials found")

        price_resp = self.client.get(
            reverse("main:shop"), {"price": "3500_7000", "usb": "1"}
        )
        self.assertEqual(price_resp.status_code, 200)
        self.assertContains(price_resp, "Sora Air-Pulse Rose")

    def test_product_detail_page_renders(self):
        response = self.client.get(
            reverse("main:product_detail", kwargs={"slug": self.product.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sora Air-Pulse Rose")
        self.assertContains(response, "Save KES 1,400")
        self.assertEqual(self.product.discount_percentage, 19)

    def test_legal_page_renders(self):
        response = self.client.get(reverse("main:legal"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Legal &amp; Privacy Standards")

    def test_cart_page_renders(self):
        response = self.client.get(reverse("main:cart"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Proceed to Checkout")

    def test_cart_summary_api_and_checkout_get_calculate_totals(self):
        items = [{"id": self.product.id, "qty": 2, "color": "Midnight Plum"}]
        api_resp = self.client.post(
            reverse("main:cart_summary_api"),
            data=json.dumps({"items": items}),
            content_type="application/json",
        )
        self.assertEqual(api_resp.status_code, 200)
        self.assertEqual(api_resp.json()["subtotal_kes"], 11600)

        get_resp = self.client.get(
            reverse("main:checkout"),
            {"items": json.dumps(items)},
        )
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, "KES 11,600")
        self.assertContains(get_resp, "Free")

    def test_wagtail_cms_admin_route_available(self):
        response = self.client.get("/cms/")
        self.assertIn(response.status_code, (200, 302))

    def test_checkout_creates_order_and_sends_both_emails(self):
        payload = json.dumps(
            [{"id": self.product.id, "qty": 1, "color": "Midnight Plum"}]
        )
        response = self.client.post(
            reverse("main:checkout"),
            {
                "full_name": "Amina Mwangi",
                "email": "amina@example.com",
                "phone": "+254712345678",
                "delivery_zone": "nairobi",
                "delivery_address": "Kilimani, Nairobi",
                "delivery_notes": "Call on arrival",
                "cart_payload": payload,
            },
        )
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(email="amina@example.com")
        self.assertEqual(order.subtotal_kes, 5800)
        self.assertEqual(order.delivery_fee_kes, 300)
        self.assertEqual(order.total_kes, 6100)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn("amina@example.com", mail.outbox[0].to)
        self.assertIn("care@sety.co.ke", mail.outbox[1].to)
