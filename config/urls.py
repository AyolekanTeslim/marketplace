"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from marketplace_app.views import CategoryViewSet, ListingViewSet,listing_page, signup, add_listing, buy, my_orders, seller_orders, update_order, seller_profile

router = DefaultRouter()
router.register('categories', CategoryViewSet)
router.register('listings', ListingViewSet)

urlpatterns = [path('seller-orders/', seller_orders),path('order/<int:order_id>/<str:status>/', update_order),path('my-orders/', my_orders),path('buy/<int:listing_id>/', buy),path('add/', add_listing),path('login/', auth_views.LoginView.as_view(template_name='login.html')),path('signup/', signup),path('', listing_page),path('admin/', admin.site.urls),path('api/', include(router.urls)),path('logout/', auth_views.LogoutView.as_view()),]

from marketplace_app.payments import pay_order, verify_payment

urlpatterns[:0]= [
   
    path("order/<int:order_id>/pay/", pay_order),
    path("payment/verify/", verify_payment),
]
from marketplace_app.bank import bank_details

urlpatterns[:0] = [path('seller/<str:username>/', seller_profile),path("bank-details/", bank_details)]

from marketplace_app.views import edit_listing, delete_listing
urlpatterns[:0] = [path("edit/<int:listing_id>/", edit_listing), path("delete/<int:listing_id>/", delete_listing)]

from marketplace_app.views import confirm_received
urlpatterns[:0] = [path("order/<int:order_id>/received/", confirm_received)]

from marketplace_app.views import leave_review
urlpatterns[:0] = [path("order/<int:order_id>/review/", leave_review)]

from marketplace_app.views import listing_detail, add_photos
urlpatterns[:0] = [path("listing/<int:listing_id>/", listing_detail), path("listing/<int:listing_id>/photos/", add_photos)]