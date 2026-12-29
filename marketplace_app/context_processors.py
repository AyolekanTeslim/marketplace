def order_count(request):
    if request.user.is_authenticated:
        from .models import Order
        return {"nav_order_count": Order.objects.filter(buyer=request.user).count()}
    return {}