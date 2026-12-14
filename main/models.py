import uuid

from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Page


class Category(models.Model):
    """Product category for organizing the catalog and SEO landing pages."""

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    tagline = models.CharField(
        max_length=180,
        blank=True,
        help_text="Short conversion-focused subtitle shown on category cards.",
    )
    description = models.TextField(blank=True)
    thumbnail = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True,
        help_text="Thumbnail image uploaded when adding a category.",
    )
    meta_title = models.CharField(max_length=160, blank=True)
    meta_description = models.CharField(max_length=260, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["display_order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Adult wellness / intimacy product tailored for the Kenyan e-commerce market.
    Includes KES pricing, body-safe material specs, discreet delivery flags, and SEO fields.
    """

    class MaterialChoice(models.TextChoices):
        MEDICAL_SILICONE = "medical_silicone", "Medical-Grade Silicone"
        ABS_PLASTIC = "abs_plastic", "Body-Safe ABS Plastic"
        BOROSILICATE_GLASS = "glass", "Borosilicate Glass"
        STAINLESS_STEEL = "stainless_steel", "Stainless Steel"
        WATER_BASED = "water_based", "Water-Based Formula"
        TPE = "tpe", "Phthalate-Free TPE"
        VEGAN_LEATHER = "vegan_leather", "Vegan Leather & Metal"

    class PowerSourceChoice(models.TextChoices):
        USB_RECHARGEABLE = "usb", "USB Rechargeable"
        MAGNETIC_USB = "magnetic_usb", "Magnetic USB Rechargeable"
        BATTERIES = "batteries", "AAA / AA Batteries"
        MANUAL = "manual", "Non-Powered / Manual"

    class WaterproofChoice(models.TextChoices):
        IPX7 = "ipx7", "IPX7 Submersible Waterproof"
        SPLASHPROOF = "splashproof", "Splashproof (Easy Wash)"
        NOT_WATERPROOF = "none", "Keep Dry / Wipe Clean"

    class NoiseLevelChoice(models.TextChoices):
        SILENT = "silent", "Silent (Non-Motorized)"
        WHISPER = "whisper", "Whisper Quiet (<40 dB)"
        MODERATE = "moderate", "Moderate Hum (40–55 dB)"

    # Core identity & SEO
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    sku = models.CharField(max_length=64, unique=True)
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    brand = models.CharField(max_length=120, blank=True)
    short_tagline = models.CharField(
        max_length=220,
        help_text="One-line benefit hook shown on cards and below the title.",
    )
    description = models.TextField(
        help_text="Full persuasive description covering sensation, use cases, and comfort."
    )
    meta_title = models.CharField(max_length=160, blank=True)
    meta_description = models.CharField(max_length=260, blank=True)

    # Kenyan Shilling (KES) Pricing & Inventory
    price_kes = models.PositiveIntegerField(
        help_text="Selling price in Kenyan Shillings (KES)."
    )
    compare_at_price_kes = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Original price in KES before discount (leave blank if not on offer).",
    )
    stock_quantity = models.PositiveIntegerField(default=10)
    low_stock_threshold = models.PositiveIntegerField(default=4)

    # Intimate Product Specifications (Crucial for buyer confidence)
    material = models.CharField(
        max_length=40,
        choices=MaterialChoice.choices,
        default=MaterialChoice.MEDICAL_SILICONE,
    )
    is_body_safe = models.BooleanField(
        default=True, help_text="Phthalate-free, body-safe certified."
    )
    power_source = models.CharField(
        max_length=30,
        choices=PowerSourceChoice.choices,
        default=PowerSourceChoice.MAGNETIC_USB,
    )
    waterproof_rating = models.CharField(
        max_length=30,
        choices=WaterproofChoice.choices,
        default=WaterproofChoice.IPX7,
    )
    noise_level = models.CharField(
        max_length=30,
        choices=NoiseLevelChoice.choices,
        default=NoiseLevelChoice.WHISPER,
    )
    vibration_modes = models.CharField(
        max_length=120,
        blank=True,
        help_text="e.g., '10 intensities & 7 rhythmic patterns'",
    )
    dimensions_cm = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., '18.5 cm length × 3.4 cm max width'",
    )
    insertable_length_cm = models.CharField(
        max_length=60, blank=True, help_text="Optional insertable length in cm."
    )
    available_colors = models.CharField(
        max_length=180,
        default="Midnight Plum, Blush Rose",
        help_text="Comma-separated color options.",
    )
    care_instructions = models.TextField(
        blank=True,
        default="Clean before and after every use with warm water and mild antibacterial soap or toy cleaner. Pair with water-based lubricant only.",
    )
    whats_in_the_box = models.TextField(
        blank=True,
        default="1× Main unit, 1× Magnetic USB charging cable, 1× Satin storage pouch, 1× Quick-start guide.",
    )

    # Kenya Logistics, Discreetness & Payment Trust
    is_discreet_packaging = models.BooleanField(
        default=True,
        help_text="Shipped in plain unmarked packaging with no adult branding.",
    )
    same_day_nairobi = models.BooleanField(
        default=True,
        help_text="Eligible for same-day rider delivery within Nairobi.",
    )
    pay_on_delivery = models.BooleanField(
        default=True,
        help_text="Supports M-Pesa / Cash on delivery within Nairobi.",
    )
    countrywide_delivery_eta = models.CharField(
        max_length=100,
        default="24–48 hrs countrywide (Mombasa, Kisumu, Nakuru, Eldoret)",
    )

    # Merchandising & Social Proof
    primary_image = models.CharField(
        max_length=300,
        blank=True,
        help_text="Static path or URL for the primary product image.",
    )
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.85)
    review_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    is_bestseller = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_bestseller", "-is_featured", "-created_at"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_active", "is_bestseller"]),
            models.Index(fields=["price_kes"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("main:product_detail", kwargs={"slug": self.slug})

    @property
    def is_in_stock(self):
        return self.stock_quantity > 0

    @property
    def is_low_stock(self):
        return 0 < self.stock_quantity <= self.low_stock_threshold

    @property
    def discount_percentage(self):
        if self.compare_at_price_kes and self.compare_at_price_kes > self.price_kes:
            diff = self.compare_at_price_kes - self.price_kes
            return round((diff / self.compare_at_price_kes) * 100)
        return 0

    @property
    def savings_kes(self):
        if self.compare_at_price_kes and self.compare_at_price_kes > self.price_kes:
            return self.compare_at_price_kes - self.price_kes
        return 0

    @property
    def color_list(self):
        return [c.strip() for c in self.available_colors.split(",") if c.strip()]

    def __str__(self):
        return f"{self.name} (KES {self.price_kes:,})"


class ProductImage(models.Model):
    """Additional gallery images for a product."""

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="gallery_images"
    )
    image_url = models.CharField(max_length=300)
    alt_text = models.CharField(max_length=200, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return f"Image for {self.product.name}"


class ProductReview(models.Model):
    """Verified buyer reviews to build social proof."""

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="reviews"
    )
    reviewer_name = models.CharField(
        max_length=100, help_text="e.g., 'Brenda W. — Westlands'"
    )
    rating = models.PositiveSmallIntegerField(default=5)
    title = models.CharField(max_length=140)
    comment = models.TextField()
    verified_purchase = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.rating}★ on {self.product.name} by {self.reviewer_name}"


class Order(models.Model):
    """Customer order for Kenyan fulfillment & email/phone reconciliation."""

    class DeliveryZone(models.TextChoices):
        NAIROBI = "nairobi", "Nairobi Same-Day Rider (KES 300)"
        COUNTRYWIDE = "countrywide", "Countrywide Courier 24–48h (KES 450)"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending Reconciliation"
        CONFIRMED = "confirmed", "Confirmed"
        DISPATCHED = "dispatched", "Dispatched"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"

    order_number = models.CharField(max_length=20, unique=True, editable=False)
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(
        max_length=30,
        help_text="Kenyan phone number for M-Pesa & delivery reconciliation.",
    )
    delivery_zone = models.CharField(
        max_length=20,
        choices=DeliveryZone.choices,
        default=DeliveryZone.NAIROBI,
    )
    delivery_address = models.TextField(
        help_text="Estate, street, building, or pickup town."
    )
    delivery_notes = models.TextField(blank=True)

    subtotal_kes = models.PositiveIntegerField(default=0)
    delivery_fee_kes = models.PositiveIntegerField(default=0)
    total_kes = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"STY-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_number} — {self.full_name} (KES {self.total_kes:,})"


class OrderItem(models.Model):
    """Individual line item belonging to an Order."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="order_items"
    )
    product_name = models.CharField(max_length=200)
    color = models.CharField(max_length=80, blank=True)
    unit_price_kes = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField(default=1)
    line_total_kes = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantity}× {self.product_name} ({self.order.order_number})"


class BlogIndexPage(Page):
    """Wagtail CMS index page for editorial wellness guides and journal posts."""

    intro = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
    ]

    subpage_types = ["main.BlogPage"]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["posts"] = (
            BlogPage.objects.live().public().descendant_of(self).order_by("-first_published_at")
        )
        return context


class BlogPage(Page):
    """Wagtail CMS article page for SEO wellness content."""

    date = models.DateField("Post date")
    summary = models.CharField(max_length=250, blank=True)
    body = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("date"),
        FieldPanel("summary"),
        FieldPanel("body"),
    ]

    parent_page_types = ["main.BlogIndexPage"]
