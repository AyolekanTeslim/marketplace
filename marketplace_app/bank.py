from urllib.error import HTTPError
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.template import RequestContext, Template
from .models import SellerProfile
from .payments import paystack

PAGE = """<h1>Your bank details</h1>
<p>{{ message }}</p>
<form method="post">{% csrf_token %}
<p>Bank: <select name="bank">{% for b in banks %}<option value="{{ b.code }}">{{ b.name }}</option>{% endfor %}</select></p>
<p>Account number: <input name="account_number" maxlength="10" required></p>
<button type="submit">Save</button></form>
<a href="/">Back to marketplace</a>"""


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