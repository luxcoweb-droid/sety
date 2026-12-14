from .models import Category


def store_navigation(request):
    """Provide active categories for header mega-modal and footer navigation."""
    return {
        "nav_categories": Category.objects.filter(is_active=True),
    }
