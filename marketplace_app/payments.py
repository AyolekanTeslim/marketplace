import json
import os
import uuid
from urllib.request import Request, urlopen

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect

from .models import Order, SellerProfile


def paystack(path, data=None):
    request = Request(
        "https://api.paystack.co" + path,
        data=json.dumps(data).encode() if data else None,
        headers={
            "Authorization": "Bearer " + os.environ["PAYSTACK_SECRET_KEY"],
            "Content-Type": "application/json",
            "User-Agent": "Koria/1.0",
        },
    )
    with urlopen(request, timeout=30) as response:
        return json.load(response)["data"]


@login_required(login_url="/login/")
def pay_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, buyer=request.user, status="pending")
    if order.amount is None:
        order.amount = order.listing.price
    order.reference = "koria-" + uuid.uuid4().hex
    order.save()
    profile = SellerProfile.objects.filter(user=order.listing.seller).first()
    if not profile or not profile.subaccount_code:
        return HttpResponse("This seller has not added bank details yet.")
    data = paystack("/transaction/initialize", {
        "email": request.user.email or f"buyer{request.user.id}@example.com",
        "amount": int(order.amount * 100),
        "reference": order.reference,
"subaccount": profile.subaccount_code,
        "callback_url": request.build_absolute_uri("/payment/verify/"),
    })
    return redirect(data["authorization_url"])


@login_required(login_url="/login/")
def verify_payment(request):
    order = get_object_or_404(Order, reference=request.GET.get("reference"), buyer=request.user)
    data = paystack("/transaction/verify/" + order.reference)
    if (data["status"] == "success" and data["currency"] == "NGN"
            and data["amount"] == int(order.amount * 100)):
        if order.status == "pending":
            order.status = "paid"
            order.save()
        return HttpResponse("Payment successful. Thank you!")
    return HttpResponse("Payment not confirmed yet.")