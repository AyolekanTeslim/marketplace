from urllib.error import HTTPError
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.template import RequestContext, Template
from .models import SellerProfile
from .payments import paystack

PAGE = """{% extends "base.html" %}
{% block content %}
<style>
    .auth-card { max-width: 420px; margin: 40px auto; background: #fff; padding: 30px; border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,0.08); }
    .auth-card h1 { color: #0d5c45; margin-top: 0; text-align: center; }
    .auth-card label { display: block; margin-bottom: 6px; font-weight: 600; }
    .auth-card select, .auth-card input { width: 100%; padding: 10px 12px; border: 1px solid #ccc; border-radius: 8px; box-sizing: border-box; font-size: 16px; margin-bottom: 16px; }
    .auth-card .btn-orange { width: 100%; padding: 12px; font-size: 16px; border: none; cursor: pointer; }
    .auth-card .note { text-align: center; color: #0d5c45; font-weight: 600; }
    .auth-card .back { display: block; text-align: center; margin-top: 16px; color: #0d5c45; font-weight: 600; }
</style>
<div class="auth-card">
    <h1>Your bank details</h1>
    <p class="note">{{ message }}</p>
    <form method="post">{% csrf_token %}
        <label>Bank</label>
        <select name="bank">{% for b in banks %}<option value="{{ b.code }}">{{ b.name }}</option>{% endfor %}</select>
        <label>Account number</label>
        <input name="account_number" maxlength="10" required>
        <button type="submit" class="btn btn-orange">Save</button>
    </form>
    <a class="back" href="/">Back to marketplace</a>
</div>
{% endblock %}"""


@login_required(login_url="/login/")
def bank_details(request):
    profile, _ = SellerProfile.objects.get_or_create(user=request.user)
    message = "Your bank details are already saved." if profile.subaccount_code else ""
    if request.method == "POST" and not profile.subaccount_code:
        try:
            data = paystack("/subaccount", {
                "business_name": request.user.username,
                "settlement_bank": request.POST["bank"],
                "account_number": request.POST["account_number"],
                "percentage_charge": 5,
            })
            profile.subaccount_code = data["subaccount_code"]
            profile.save()
            message = "Saved. Koria keeps 5% of each sale."
        except HTTPError as error:
            message = "Paystack said: " + error.read().decode()
    page = Template(PAGE)
    context = {"message": message, "banks": paystack("/bank?currency=NGN")}
    return HttpResponse(page.render(RequestContext(request, context)))