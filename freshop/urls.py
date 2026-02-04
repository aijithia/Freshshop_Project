from django.urls import path
from .views import (
    view_products, add_to_cart, view_cart, checkout,
    register, login_user, logout_user, remove_from_cart, my_orders
)

urlpatterns = [
    path('', login_user, name='login'),
    path('home/', view_products, name='view_products'),

    path('register/', register, name='register'),
    path('logout/', logout_user, name='logout'),

    path('add-to-cart/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/', view_cart, name='view_cart'),
    path('checkout/', checkout, name='checkout'),
    path('remove-from-cart/<int:product_id>/', remove_from_cart, name='remove_from_cart'),
    path('my-orders/', my_orders, name='my_orders'),
]
