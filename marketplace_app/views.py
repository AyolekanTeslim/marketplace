from rest_framework import viewsets
from .models import Category,Listing, Order
from .serializers import CategorySerializer,ListingSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class ListingViewSet(viewsets.ModelViewSet):
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer

from django.shortcuts import render

def listing_page(request):
    q = request.GET.get("q", "")
    category = request.GET.get("category", "")
    listings = Listing.objects.all()
    if q:
        listings = listings.filter(title__icontains=q)
    if category.isdigit():
        listings = listings.filter(category_id=category)
    return render(request, 'listings.html', {'listings': listings, 'q': q, 'category': category, 'categories': Category.objects.all()})
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect

def signup(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('/login/')
    return render(request, 'signup.html', {'form': form})
from django.contrib.auth.decorators import login_required
from django.forms import modelform_factory

ListingForm = modelform_factory(Listing, fields=["title", "description", "price", "category", "image"])

@login_required(login_url="/login/")
def add_listing(request):
    form = ListingForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        listing = form.save(commit=False)
        listing.seller = request.user
        listing.save()
        return redirect("/")
    return render(request, "add_listing.html", {"form": form})

from django.shortcuts import get_object_or_404
from django.db.models import Avg
from .models import Review
from .models import ListingImage

@login_required(login_url="/login/")
def buy(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    if listing.seller == request.user:
        return redirect('/')
    if request.method == 'POST':
        address = request.POST.get('address', '').strip()
        phone = request.POST.get('phone', '').strip()
        if address and phone:
            Order.objects.create(listing=listing, buyer=request.user, address=address, phone=phone[:20])
            return redirect('/my-orders/')
    return render(request, 'checkout.html', {'listing': listing})

@login_required
def my_orders(request):
    orders = Order.objects.filter(buyer=request.user)
    return render(request, 'my_orders.html', {'orders': orders})

@login_required
def seller_orders(request):
    orders = Order.objects.filter(listing__seller=request.user)
    return render(request, 'seller_orders.html', {'orders': orders})

@login_required
def update_order(request, order_id, status):
    order = get_object_or_404(Order, id=order_id, listing__seller=request.user)
    if request.method == 'POST' and (order.status, status) in [('paid', 'shipped'), ('shipped', 'delivered')]:
        order.status = status
        order.save()
    return redirect('/seller-orders/')

@login_required(login_url="/login/")
def seller_profile(request, username):
    seller = get_object_or_404(User, username=username)
    listings = Listing.objects.filter(seller=seller)
    reviews = Review.objects.filter(seller=seller).order_by("-created_at")
    average = reviews.aggregate(Avg("rating"))["rating__avg"]
    return render(request, "seller_profile.html", {"seller": seller, "listings": listings, "reviews": reviews, "average": average})
@login_required(login_url="/login/")
def edit_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, seller=request.user)
    form = ListingForm(request.POST or None, request.FILES or None, instance=listing)
    if form.is_valid():
        form.save()
        return redirect("/seller/" + request.user.username + "/")
    return render(request, "add_listing.html", {"form": form})

@login_required(login_url="/login/")
def delete_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, seller=request.user)
    sold = Order.objects.filter(listing=listing).exclude(status="pending").exists()
    if request.method == "POST" and not sold:
        listing.delete()
        return redirect("/seller/" + request.user.username + "/")
    return render(request, "delete_listing.html", {"listing": listing, "sold": sold})

@login_required(login_url="/login/")
def confirm_received(request, order_id):
    order = get_object_or_404(Order, id=order_id, buyer=request.user)
    if request.method == "POST" and order.status == "delivered":
        order.status = "received"
        order.save()
    return redirect("/my-orders/")

@login_required(login_url="/login/")
def leave_review(request, order_id):
    order = get_object_or_404(Order, id=order_id, buyer=request.user, status="received")
    if Review.objects.filter(order=order).exists():
        return redirect("/my-orders/")
    if request.method == "POST":
        rating = int(request.POST.get("rating", 5))
        rating = max(1, min(5, rating))
        comment = request.POST.get("comment", "").strip()[:300]
        Review.objects.create(order=order, seller=order.listing.seller, buyer=request.user, rating=rating, comment=comment)
        return redirect("/my-orders/")
    return render(request, "review.html", {"order": order})

def listing_detail(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    return render(request, "listing_detail.html", {"listing": listing})

@login_required(login_url="/login/")
def add_photos(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, seller=request.user)
    if request.method == "POST":
        for f in request.FILES.getlist("photos")[:6]:
            ListingImage.objects.create(listing=listing, image=f)
        return redirect("/listing/" + str(listing.id) + "/")
    return render(request, "add_photos.html", {"listing": listing})