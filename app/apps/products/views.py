from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Count
from django.shortcuts import get_object_or_404, redirect, render

from .models import Order, Product


def is_shopkeeper(user):
    return getattr(user, 'user_type', None) == 'shopkeeper'


def is_admin(user):
    return getattr(user, 'user_type', None) == 'admin'


def product_list(request):
    products = Product.objects.all().order_by('-created_at')
    cart_item_map = {}

    if request.user.is_authenticated and getattr(request.user, 'user_type', None) == 'user':
        from apps.cart.models import Cart

        try:
            cart = Cart.objects.get(user=request.user)
            cart_item_map = {item.product_id: item for item in cart.items.all()}
        except Cart.DoesNotExist:
            cart_item_map = {}

    if cart_item_map:
        for product in products:
            product.cart_item = cart_item_map.get(product.id)
    else:
        for product in products:
            product.cart_item = None

    return render(
        request,
        'products/product_list.html',
        {
            'products': products,
            'cart_item_map': cart_item_map,
        },
    )


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'products/product_detail.html', {'product': product})


@login_required
@user_passes_test(is_shopkeeper)
def add_product(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        category = request.POST.get('category')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        if not all([name, category, price, description, stock]):
            messages.error(request, 'All fields are required.')
        else:
            Product.objects.create(
                shopkeeper=request.user,
                name=name,
                category=category,
                price=price,
                stock=stock,
                description=description,
                image=image,
            )
            messages.success(request, 'Product added successfully.')
            return redirect('products:list')

    return render(request, 'products/add_product.html')


@login_required
def place_order(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        shipping_address = request.POST.get('shipping_address')
        phone = request.POST.get('phone')

        if not all([shipping_address, phone]):
            messages.error(request, 'Please fill all fields.')
        elif quantity > product.stock:
            messages.error(request, 'Insufficient stock.')
        else:
            total_price = product.price * quantity
            Order.objects.create(
                user=request.user,
                product=product,
                quantity=quantity,
                total_price=total_price,
                shipping_address=shipping_address,
                phone=phone,
            )
            product.stock -= quantity
            product.save()
            messages.success(request, 'Order placed successfully!')
            return redirect('products:my_orders')

    return render(request, 'products/place_order.html', {'product': product})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'products/my_orders.html', {'orders': orders})


@login_required
@user_passes_test(is_admin)
def view_all_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'products/view_all_orders.html', {'orders': orders})


@login_required
@user_passes_test(is_admin)
def sales_report(request):
    total_orders = Order.objects.count()
    total_revenue = Order.objects.aggregate(Sum('total_price'))['total_price__sum'] or 0
    orders_by_status = Order.objects.values('status').annotate(count=Count('id'))
    recent_orders = Order.objects.all().order_by('-created_at')[:10]
    
    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'orders_by_status': orders_by_status,
        'recent_orders': recent_orders,
    }
    return render(request, 'products/sales_report.html', context)
