from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from .models import Category, Order, Product, ProductReview


class CategorySnippetViewSet(SnippetViewSet):
    model = Category
    icon = "tag"
    menu_label = "Categories"
    list_display = ("name", "slug", "display_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "tagline")


class ProductSnippetViewSet(SnippetViewSet):
    model = Product
    icon = "pick"
    menu_label = "Products"
    list_display = (
        "name",
        "category",
        "price_kes",
        "stock_quantity",
        "is_featured",
        "is_bestseller",
        "is_active",
    )
    list_filter = ("category", "is_featured", "is_bestseller", "is_active")
    search_fields = ("name", "sku", "short_tagline", "brand")


class OrderSnippetViewSet(SnippetViewSet):
    model = Order
    icon = "doc-full"
    menu_label = "Orders"
    list_display = (
        "order_number",
        "full_name",
        "phone",
        "email",
        "total_kes",
        "delivery_zone",
        "status",
        "created_at",
    )
    list_filter = ("status", "delivery_zone", "created_at")
    search_fields = ("order_number", "full_name", "email", "phone")


class ProductReviewSnippetViewSet(SnippetViewSet):
    model = ProductReview
    icon = "comment"
    menu_label = "Reviews"
    list_display = ("product", "reviewer_name", "rating", "verified_purchase", "created_at")
    list_filter = ("rating", "verified_purchase")
    search_fields = ("reviewer_name", "title", "comment")


class StorefrontGroup(SnippetViewSetGroup):
    menu_label = "Storefront"
    menu_icon = "folder-open-inverse"
    menu_order = 200
    items = (
        ProductSnippetViewSet,
        CategorySnippetViewSet,
        OrderSnippetViewSet,
        ProductReviewSnippetViewSet,
    )


register_snippet(StorefrontGroup)
