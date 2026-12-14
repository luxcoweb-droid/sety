import json

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.views.decorators.http import require_POST

from .models import Category, Order, OrderItem, Product


def home(request):
    """High-converting landing page with hero spotlight carousel, featured items, and bestsellers."""
    featured_products = list(
        Product.objects.filter(is_active=True, is_featured=True)
        .select_related("category")
        .prefetch_related("gallery_images")
        .order_by("-created_at")[:8]
    )
    if featured_products:
        hero_products = featured_products[:5]
    else:
        hero_products = list(
            Product.objects.filter(is_active=True)
            .select_related("category")
            .prefetch_related("gallery_images")
            .order_by("-created_at")[:5]
        )

    bestsellers = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("gallery_images")
        .order_by("-is_bestseller", "-is_featured", "-created_at")[:8]
    )
    hero_product = hero_products[0] if hero_products else None

    return render(
        request,
        "main/home.html",
        {
            "featured_products": featured_products,
            "bestsellers": bestsellers,
            "hero_products": hero_products,
            "hero_product": hero_product,
        },
    )


def shop(request):
    """Filterable, sortable catalog page optimized for conversion and SEO."""
    products = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("gallery_images")
    )
    categories = Category.objects.filter(is_active=True)

    category_slug = request.GET.get("category", "").strip()
    active_category = None
    if category_slug:
        active_category = get_object_or_404(Category, slug=category_slug, is_active=True)
        products = products.filter(category=active_category)

    query = request.GET.get("q", "").strip()
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(short_tagline__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )

    if request.GET.get("waterproof") == "1":
        products = products.filter(waterproof_rating=Product.WaterproofChoice.IPX7)

    if request.GET.get("usb") == "1":
        products = products.filter(
            power_source__in=[
                Product.PowerSourceChoice.USB_RECHARGEABLE,
                Product.PowerSourceChoice.MAGNETIC_USB,
            ]
        )

    if request.GET.get("nairobi") == "1":
        products = products.filter(same_day_nairobi=True)

    if request.GET.get("offer") == "1":
        products = products.filter(compare_at_price_kes__isnull=False)

    price_tier = request.GET.get("price", "").strip()
    if price_tier == "under_3500":
        products = products.filter(price_kes__lt=3500)
    elif price_tier == "3500_7000":
        products = products.filter(price_kes__gte=3500, price_kes__lte=7000)
    elif price_tier == "over_7000":
        products = products.filter(price_kes__gt=7000)

    sort = request.GET.get("sort", "bestsellers")
    if sort == "price_asc":
        products = products.order_by("price_kes")
    elif sort == "price_desc":
        products = products.order_by("-price_kes")
    elif sort == "newest":
        products = products.order_by("-created_at")
    else:
        products = products.order_by("-is_bestseller", "-is_featured", "-created_at")

    return render(
        request,
        "main/shop.html",
        {
            "products": products,
            "categories": categories,
            "active_category": active_category,
            "sort": sort,
            "price_tier": price_tier,
        },
    )


def product_detail(request, slug):
    """Detailed product page with specs, Kenyan delivery info, reviews, and related items."""
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related(
            "gallery_images", "reviews"
        ),
        slug=slug,
        is_active=True,
    )
    related_products = (
        Product.objects.filter(is_active=True)
        .exclude(id=product.id)
        .select_related("category")[:4]
    )

    return render(
        request,
        "main/product_detail.html",
        {
            "product": product,
            "reviews": product.reviews.all(),
            "related_products": related_products,
        },
    )


def legal(request):
    """Base template for legal, privacy, and discreet billing/delivery policies."""
    return render(request, "main/legal.html")


def _resolve_cart(raw_cart, delivery_zone=Order.DeliveryZone.NAIROBI):
    """Parse raw [{id, qty, color}] JSON and compute authoritative KES totals."""
    if isinstance(raw_cart, str):
        try:
            cart_entries = json.loads(raw_cart)
        except (TypeError, ValueError):
            cart_entries = []
    elif isinstance(raw_cart, list):
        cart_entries = raw_cart
    else:
        cart_entries = []

    if delivery_zone not in {Order.DeliveryZone.NAIROBI, Order.DeliveryZone.COUNTRYWIDE}:
        delivery_zone = Order.DeliveryZone.NAIROBI

    validated_items = []
    subtotal_kes = 0
    if isinstance(cart_entries, list):
        for entry in cart_entries:
            try:
                pid = int(entry.get("id"))
                qty = max(1, int(entry.get("qty", 1)))
            except (TypeError, ValueError, AttributeError):
                continue

            product = Product.objects.filter(id=pid, is_active=True).first()
            if not product:
                continue

            line_total = product.price_kes * qty
            subtotal_kes += line_total
            validated_items.append(
                {
                    "product": product,
                    "color": str(entry.get("color", ""))[:80],
                    "qty": qty,
                    "unit_price_kes": product.price_kes,
                    "line_total_kes": line_total,
                }
            )

    if subtotal_kes == 0 or subtotal_kes >= 8000:
        delivery_fee_kes = 0
    elif delivery_zone == Order.DeliveryZone.COUNTRYWIDE:
        delivery_fee_kes = 450
    else:
        delivery_fee_kes = 300

    return {
        "items": validated_items,
        "subtotal_kes": subtotal_kes,
        "delivery_fee_kes": delivery_fee_kes,
        "total_kes": subtotal_kes + delivery_fee_kes,
        "delivery_zone": delivery_zone,
    }


def cart(request):
    """Minimal discreet bag page."""
    return render(request, "main/cart.html")


@require_POST
def cart_summary_api(request):
    """Return authoritative product details and KES totals for localStorage {id, qty, color} items."""
    try:
        body = json.loads(request.body.decode("utf-8") or "{}")
    except (TypeError, ValueError, UnicodeDecodeError):
        body = {}

    resolved = _resolve_cart(body.get("items", []))
    items_payload = [
        {
            "id": item["product"].id,
            "name": item["product"].name,
            "url": item["product"].get_absolute_url(),
            "image": static(item["product"].primary_image) if item["product"].primary_image else "",
            "color": item["color"],
            "qty": item["qty"],
            "unit_price_kes": item["unit_price_kes"],
            "line_total_kes": item["line_total_kes"],
        }
        for item in resolved["items"]
    ]
    return JsonResponse(
        {
            "items": items_payload,
            "subtotal_kes": resolved["subtotal_kes"],
            "delivery_fee_kes": resolved["delivery_fee_kes"],
            "total_kes": resolved["total_kes"],
        }
    )


def _send_order_emails(order):
    """Notify both the customer and the business about a new order."""
    items_lines = "\n".join(
        f"- {item.quantity}x {item.product_name}"
        f"{f' ({item.color})' if item.color and item.color != 'Default' else ''}"
        f" — KES {item.line_total_kes:,}"
        for item in order.items.all()
    )
    delivery_label = "Free" if order.delivery_fee_kes == 0 else f"KES {order.delivery_fee_kes:,}"

    customer_body = (
        f"Hi {order.full_name},\n\n"
        f"Thank you for your order with Sety Kenya.\n\n"
        f"Order Reference: {order.order_number}\n"
        f"Items:\n{items_lines}\n\n"
        f"Subtotal: KES {order.subtotal_kes:,}\n"
        f"Delivery ({order.get_delivery_zone_display()}): {delivery_label}\n"
        f"Total: KES {order.total_kes:,}\n\n"
        f"We will reach out on {order.phone} for payment reconciliation and discreet dispatch.\n\n"
        f"Warm regards,\nSety Kenya"
    )
    send_mail(
        subject=f"Order Received — {order.order_number}",
        message=customer_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[order.email],
        fail_silently=False,
    )

    business_body = (
        f"New order placed on Sety Kenya!\n\n"
        f"Order Reference: {order.order_number}\n"
        f"Customer: {order.full_name}\n"
        f"Email: {order.email}\n"
        f"Phone (Reconciliation): {order.phone}\n"
        f"Zone: {order.get_delivery_zone_display()}\n"
        f"Address: {order.delivery_address}\n"
        f"Notes: {order.delivery_notes or 'None'}\n\n"
        f"Items:\n{items_lines}\n\n"
        f"Subtotal: KES {order.subtotal_kes:,}\n"
        f"Delivery: {delivery_label}\n"
        f"Total: KES {order.total_kes:,}\n"
    )
    send_mail(
        subject=f"[New Order] {order.order_number} — KES {order.total_kes:,}",
        message=business_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[settings.BUSINESS_ORDER_EMAIL],
        fail_silently=False,
    )


def checkout(request):
    """Collect customer email & phone, persist Order, and notify both parties."""
    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        delivery_zone = request.POST.get("delivery_zone", Order.DeliveryZone.NAIROBI)
        delivery_address = request.POST.get("delivery_address", "").strip()
        delivery_notes = request.POST.get("delivery_notes", "").strip()
        raw_cart = request.POST.get("cart_payload", "[]")

        resolved = _resolve_cart(raw_cart, delivery_zone)
        context = {
            "form_data": request.POST,
            "checkout_items": resolved["items"],
            "subtotal_kes": resolved["subtotal_kes"],
            "delivery_fee_kes": resolved["delivery_fee_kes"],
            "total_kes": resolved["total_kes"],
            "delivery_zone": resolved["delivery_zone"],
            "raw_cart_json": raw_cart,
        }

        if not all([full_name, email, phone, delivery_address]):
            context["error_message"] = "Please complete your name, email, phone number, and delivery location."
            return render(request, "main/checkout.html", context)

        if not resolved["items"]:
            context["error_message"] = "Your bag is empty. Please add an item before placing an order."
            return render(request, "main/checkout.html", context)

        with transaction.atomic():
            order = Order.objects.create(
                full_name=full_name,
                email=email,
                phone=phone,
                delivery_zone=resolved["delivery_zone"],
                delivery_address=delivery_address,
                delivery_notes=delivery_notes,
                subtotal_kes=resolved["subtotal_kes"],
                delivery_fee_kes=resolved["delivery_fee_kes"],
                total_kes=resolved["total_kes"],
            )
            for item in resolved["items"]:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    product_name=item["product"].name,
                    color=item["color"],
                    unit_price_kes=item["unit_price_kes"],
                    quantity=item["qty"],
                    line_total_kes=item["line_total_kes"],
                )

        _send_order_emails(order)
        return redirect("main:order_success", order_number=order.order_number)

    raw_items = request.GET.get("items", "[]")
    delivery_zone = request.GET.get("zone", Order.DeliveryZone.NAIROBI)
    resolved = _resolve_cart(raw_items, delivery_zone)

    return render(
        request,
        "main/checkout.html",
        {
            "checkout_items": resolved["items"],
            "subtotal_kes": resolved["subtotal_kes"],
            "delivery_fee_kes": resolved["delivery_fee_kes"],
            "total_kes": resolved["total_kes"],
            "delivery_zone": resolved["delivery_zone"],
            "raw_cart_json": raw_items,
        },
    )


def order_success(request, order_number):
    """Order confirmation page displaying reference number and summary."""
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), order_number=order_number
    )
    return render(request, "main/order_success.html", {"order": order})
