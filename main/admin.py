from django.contrib import admin
from .models import Category, Order, OrderItem, Product, ProductImage, ProductReview


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class ProductReviewInline(admin.TabularInline):
    model = ProductReview
    extra = 0


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "display_order", "is_active")
    list_editable = ("display_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price_kes",
        "stock_quantity",
        "is_bestseller",
        "is_featured",
        "is_active",
    )
    list_filter = (
        "category",
        "material",
        "waterproof_rating",
        "same_day_nairobi",
        "is_active",
        "is_bestseller",
    )
    list_editable = ("price_kes", "stock_quantity", "is_bestseller", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "sku", "short_tagline", "brand")
    inlines = [ProductImageInline, ProductReviewInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "color", "unit_price_kes", "quantity", "line_total_kes")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "full_name", "phone", "email", "total_kes", "status", "created_at")
    list_filter = ("status", "delivery_zone", "created_at")
    list_editable = ("status",)
    search_fields = ("order_number", "full_name", "email", "phone")
    readonly_fields = ("order_number", "subtotal_kes", "delivery_fee_kes", "total_kes", "created_at")
    inlines = [OrderItemInline]
