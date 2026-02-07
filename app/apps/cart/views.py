from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from datetime import datetime
import random
import string

from apps.products.models import Product
from .models import Cart, CartItem, Order, OrderItem


@login_required(login_url='accounts:login')
def view_cart(request):
    """Display user's shopping cart"""
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        cart = Cart.objects.create(user=request.user)
    
    context = {
        'cart': cart,
        'cart_items': cart.items.all(),
        'cart_total': cart.get_cart_total(),
    }
    return render(request, 'cart/cart.html', context)


@login_required(login_url='accounts:login')
def add_to_cart(request, product_id):
    """Add product to cart"""
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        cart = Cart.objects.create(user=request.user)
    
    # Check if product already in cart
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    messages.success(request, f"{product.name} added to cart!")
    
    # Return to referrer or product list
    return redirect(request.POST.get('next', 'products:list'))


@login_required(login_url='accounts:login')
def update_cart_item(request, item_id):
    """Update quantity of item in cart"""
    cart_item = get_object_or_404(CartItem, id=item_id)
    
    # Check user owns this cart
    if cart_item.cart.user != request.user:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity <= 0:
        cart_item.delete()
        messages.success(request, "Item removed from cart")
    else:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, "Cart updated")
    
    return redirect('view_cart')


@login_required(login_url='accounts:login')
def remove_from_cart(request, item_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, id=item_id)
    
    # Check user owns this cart
    if cart_item.cart.user != request.user:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f"{product_name} removed from cart")
    
    return redirect('view_cart')


@login_required(login_url='accounts:login')
def checkout(request):
    """Checkout page - order review and address entry"""
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        messages.error(request, "Your cart is empty")
        return redirect('products:list')
    
    if not cart.items.exists():
        messages.error(request, "Your cart is empty")
        return redirect('products:list')
    
    if request.method == 'POST':
        shipping_address = request.POST.get('shipping_address', '').strip()
        phone = request.POST.get('phone', '').strip()
        
        if not shipping_address or not phone:
            messages.error(request, "Please provide address and phone number")
            return redirect('checkout')
        
        # Generate unique order number
        order_number = f"ORD{datetime.now().strftime('%Y%m%d')}{random.randint(10000, 99999)}"
        
        # Create order
        total_amount = cart.get_cart_total()
        order = Order.objects.create(
            user=request.user,
            order_number=order_number,
            total_amount=total_amount,
            shipping_address=shipping_address,
            phone=phone,
            status='pending'
        )
        
        # Create order items from cart
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
        
        # Clear cart
        cart.items.all().delete()
        
        messages.success(request, f"Order created. Please complete payment to confirm. Order #: {order_number}")
        return redirect('payment', order_id=order.id)
    
    context = {
        'cart': cart,
        'cart_items': cart.items.all(),
        'cart_total': cart.get_cart_total(),
    }
    return render(request, 'cart/checkout.html', context)


@login_required(login_url='accounts:login')
def payment(request, order_id):
    """Payment page"""
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        if not payment_method:
            messages.error(request, 'Please select a payment method.')
            return redirect('payment', order_id=order.id)

        if order.status != 'confirmed':
            order.status = 'confirmed'
            order.save(update_fields=['status'])

        messages.success(request, 'Payment successful! Your order is confirmed.')
        return redirect('order_confirmation', order_id=order.id)

    context = {
        'order': order,
        'order_items': order.items.all(),
    }
    return render(request, 'cart/payment.html', context)


@login_required(login_url='accounts:login')
def order_confirmation(request, order_id):
    """Order confirmation page"""
    order = get_object_or_404(Order, id=order_id)
    
    # Check user owns this order
    if order.user != request.user:
        messages.error(request, "You don't have permission to view this order")
        return redirect('products:list')
    
    context = {
        'order': order,
        'order_items': order.items.all(),
    }
    return render(request, 'cart/order_confirmation.html', context)


@login_required(login_url='accounts:login')
def order_history(request):
    """User's order history"""
    orders = Order.objects.filter(user=request.user)
    context = {
        'orders': orders,
    }
    return render(request, 'cart/order_history.html', context)


@login_required(login_url='accounts:login')
def order_detail(request, order_id):
    """Order detail page"""
    order = get_object_or_404(Order, id=order_id)
    
    # Check user owns this order
    if order.user != request.user:
        messages.error(request, "You don't have permission to view this order")
        return redirect('products:list')
    
    context = {
        'order': order,
        'order_items': order.items.all(),
    }
    return render(request, 'cart/order_detail.html', context)
