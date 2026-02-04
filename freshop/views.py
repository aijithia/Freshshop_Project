from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render
from django.shortcuts import redirect
from django.db.models import Q
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .models import Freshshop, Order, Cart

def view_products(request):
    product_list = Freshshop.objects.filter(is_available=True)
    paginator = Paginator(product_list, 6)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    return render(request, 'view_products.html', {'products': products})

@login_required
def add_to_cart(request, product_id):
    product = Freshshop.objects.get(id=product_id)
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product
    )
    if not created:
        cart_item.quantity += 1
    cart_item.save()
    return redirect('view_cart')

@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = 0
    for item in cart_items:
        total += item.product.price * item.quantity
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    for item in cart_items:
        Order.objects.create(
            user=request.user,
            product=item.product,
            quantity=item.quantity,
            status='PENDING'
        )
    cart_items.delete()   # empty cart after placing order
    return render(request, 'checkout.html')

@login_required
def view_products(request):
    if request.user.is_staff:
        return redirect('/admin/')
    query = request.GET.get('q')
    if query:
        product_list = Freshshop.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query),
            is_available=True
        )
    else:
        product_list = Freshshop.objects.filter(is_available=True)

    paginator = Paginator(product_list, 6)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)

    return render(request, 'view_products.html', {
        'products': products,
        'query': query
    })


def register(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            password=password
        )
        login(request, user)
        return redirect('view_products')

    return render(request, 'register.html')

def login_user(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        remember_me = request.POST.get('remember_me')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            if not remember_me:
                request.session.set_expiry(0)  # expires on browser close

            return redirect('view_products')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'login.html')


def logout_user(request):
    logout(request)
    return redirect('login')

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('view_cart')

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    products = Freshshop.objects.filter(id__in=cart.keys())

    for product in products:
        quantity = cart[str(product.id)]

        # Reduce stock
        product.stock -= quantity
        if product.stock <= 0:
            product.is_available = False
        product.save()

        # Create order
        Order.objects.create(
            user=request.user,
            product=product,
            quantity=quantity
        )

    request.session['cart'] = {}
    return render(request, 'checkout.html')

# @login_required
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})
