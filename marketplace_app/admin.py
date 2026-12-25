from django.contrib import admin
from .models import Category, Listing, Order, SellerProfile

admin.site.register(Category)
admin.site.register(Listing)
admin.site.register(Order)
admin.site.register(SellerProfile)