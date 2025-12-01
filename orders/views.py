from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.db import transaction
from django.conf import settings
from django.urls import reverse
from decimal import Decimal
from .models import Cart, CartItem, Order, OrderItem, Invoice, Payment
from shops.models import Product


@login_required
def cart_view(request):
    """View shopping cart"""
    if request.user.role != 'customer':
        messages.error(request, 'Only customers can access the shopping cart.')
        return redirect('shops:home')

    cart, created = Cart.objects.get_or_create(customer=request.user)
    cart_items = cart.items.all().select_related('product', 'product__shop')

    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    return render(request, 'orders/cart.html', context)


@require_POST
def add_to_cart(request, product_id):
    """Add product to cart"""

    # Check if user is authenticated
    if not request.user.is_authenticated:
        return JsonResponse({
            'error': 'Please login to add items to cart',
            'redirect': '/users/login/'
        }, status=401)

    # Check if user is a customer
    if not hasattr(request.user, 'role') or request.user.role != 'customer':
        return JsonResponse({
            'error': 'Only customers can add items to cart'
        }, status=403)

    try:
        product = get_object_or_404(Product, id=product_id, is_active=True)
        quantity = int(request.POST.get('quantity', 1))

        if quantity <= 0:
            return JsonResponse({'error': 'Invalid quantity'}, status=400)

        if quantity > product.stock_quantity:
            return JsonResponse({'error': f'Only {product.stock_quantity} items available'}, status=400)

        cart, created = Cart.objects.get_or_create(customer=request.user)

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            # Update quantity if item already exists
            new_quantity = cart_item.quantity + quantity
            if new_quantity > product.stock_quantity:
                return JsonResponse({'error': f'Only {product.stock_quantity} items available'}, status=400)
            cart_item.quantity = new_quantity
            cart_item.save()

        return JsonResponse({
            'success': True,
            'message': f'{product.name} added to cart',
            'cart_count': cart.total_items
        })
    except Exception as e:
        return JsonResponse({'error': f'Error adding to cart: {str(e)}'}, status=500)


@login_required
@require_POST
def update_cart_item(request, item_id):
    """Update cart item quantity"""
    if request.user.role != 'customer':
        return JsonResponse({'error': 'Access denied'}, status=403)

    cart_item = get_object_or_404(CartItem, id=item_id, cart__customer=request.user)
    quantity = int(request.POST.get('quantity', 1))

    if quantity <= 0:
        cart_item.delete()
        return JsonResponse({'success': True, 'message': 'Item removed from cart'})

    if quantity > cart_item.product.stock_quantity:
        return JsonResponse({'error': f'Only {cart_item.product.stock_quantity} items available'}, status=400)

    cart_item.quantity = quantity
    cart_item.save()

    return JsonResponse({
        'success': True,
        'message': 'Cart updated',
        'item_total': float(cart_item.total_price),
        'cart_total': float(cart_item.cart.total_amount)
    })


@login_required
@require_POST
def remove_from_cart(request, item_id):
    """Remove item from cart"""
    if request.user.role != 'customer':
        return JsonResponse({'error': 'Access denied'}, status=403)

    cart_item = get_object_or_404(CartItem, id=item_id, cart__customer=request.user)
    cart_item.delete()

    return JsonResponse({'success': True, 'message': 'Item removed from cart'})


@login_required
def checkout(request):
    """Checkout process"""
    if request.user.role != 'customer':
        messages.error(request, 'Only customers can checkout.')
        return redirect('shops:home')

    cart = get_object_or_404(Cart, customer=request.user)

    if not cart.items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('orders:cart')

    # Check stock availability
    for item in cart.items.all():
        if item.quantity > item.product.stock_quantity:
            messages.error(request, f'Only {item.product.stock_quantity} units of {item.product.name} available.')
            return redirect('orders:cart')

    if request.method == 'POST':
        # Process checkout
        with transaction.atomic():
            # Create order
            order = Order.objects.create(
                customer=request.user,
                payment_method=request.POST.get('payment_method', 'cash_on_delivery'),
                shipping_method=request.POST.get('shipping_method', 'standard'),
                shipping_name=request.POST.get('shipping_name'),
                shipping_email=request.POST.get('shipping_email'),
                shipping_phone=request.POST.get('shipping_phone'),
                shipping_address=request.POST.get('shipping_address'),
                shipping_city=request.POST.get('shipping_city'),
                shipping_state=request.POST.get('shipping_state'),
                shipping_postal_code=request.POST.get('shipping_postal_code'),
                customer_notes=request.POST.get('customer_notes', ''),
            )

            # Create order items
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )

                # Reduce product stock
                product = cart_item.product
                product.stock_quantity -= cart_item.quantity
                product.save()

            # Calculate order totals
            order.calculate_totals()

            # Clear cart
            cart.clear()

            # Create invoice
            Invoice.objects.create(order=order)

            messages.success(request, f'Order {order.order_number} placed successfully!')
            return redirect('orders:payment', order_id=order.id)

    # Calculate shipping costs for display
    shipping_options = [
        {'method': 'standard', 'name': 'Standard Delivery (5-7 days)', 'cost': Decimal('5.00')},
        {'method': 'express', 'name': 'Express Delivery (2-3 days)', 'cost': Decimal('15.00')},
        {'method': 'overnight', 'name': 'Overnight Delivery (1 day)', 'cost': Decimal('25.00')},
        {'method': 'pickup', 'name': 'Store Pickup', 'cost': Decimal('0.00')},
    ]

    context = {
        'cart': cart,
        'cart_items': cart.items.all(),
        'shipping_options': shipping_options,
        'user': request.user,
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def order_history(request):
    """Customer order history"""
    if request.user.role != 'customer':
        messages.error(request, 'Only customers can view order history.')
        return redirect('shops:home')

    orders = Order.objects.filter(customer=request.user).order_by('-created_at')

    # Pagination
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'orders': page_obj,
    }
    return render(request, 'orders/order_history.html', context)


@login_required
def order_detail(request, order_id):
    """Order detail view"""
    order = get_object_or_404(Order, id=order_id)

    # Check permissions
    if request.user.role == 'customer' and order.customer != request.user:
        messages.error(request, 'You can only view your own orders.')
        return redirect('orders:order_history')
    elif request.user.role == 'trader':
        # Trader can only view orders containing their products
        if not order.items.filter(product__shop__owner=request.user).exists():
            messages.error(request, 'You can only view orders containing your products.')
            return redirect('shops:trader_dashboard')
    elif request.user.role != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('shops:home')

    order_items = order.items.all().select_related('product', 'product__shop')

    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'orders/order_detail.html', context)


@login_required
@require_POST
def cancel_order(request, order_id):
    """Cancel order"""
    order = get_object_or_404(Order, id=order_id, customer=request.user)

    if not order.can_cancel:
        messages.error(request, 'This order cannot be cancelled.')
        return redirect('orders:order_detail', order_id=order.id)

    # Restore product stock
    for item in order.items.all():
        item.product.stock_quantity += item.quantity
        item.product.save()

    order.status = 'cancelled'
    order.save()

    messages.success(request, f'Order {order.order_number} has been cancelled.')
    return redirect('orders:order_detail', order_id=order.id)


# Wishlist functionality will be implemented later
def wishlist_view(request):
    """View wishlist - Coming soon"""
    messages.info(request, 'Wishlist functionality coming soon!')
    return redirect('shops:home')

def add_to_wishlist(request, product_id):
    """Add product to wishlist - Coming soon"""
    return JsonResponse({'success': False, 'message': 'Wishlist functionality coming soon!'})

def remove_from_wishlist(request, item_id):
    """Remove item from wishlist - Coming soon"""
    return JsonResponse({'success': False, 'message': 'Wishlist functionality coming soon!'})


@login_required
def payment_view(request, order_id):
    """Payment processing view"""
    order = get_object_or_404(Order, id=order_id, customer=request.user)

    if order.payment_status == 'paid':
        messages.info(request, 'This order has already been paid.')
        return redirect('orders:order_detail', order_id=order.id)

    context = {
        'order': order,
        'order_items': order.items.all(),
    }

    if order.payment_method == 'cash_on_delivery':
        # For COD, mark as confirmed and redirect to success
        order.status = 'confirmed'
        order.save()

        # Create payment record
        Payment.objects.create(
            order=order,
            payment_method='cash_on_delivery',
            amount=order.total_amount,
            status='pending'
        )

        messages.success(request, 'Order confirmed! You will pay cash on delivery.')
        return redirect('orders:payment_success', order_id=order.id)

    elif order.payment_method == 'esewa':
        # Prepare eSewa payment
        context.update({
            'esewa_config': {
                'merchant_code': settings.ESEWA_MERCHANT_CODE,
                'success_url': request.build_absolute_uri(reverse('orders:esewa_success')),
                'failure_url': request.build_absolute_uri(reverse('orders:esewa_failure')),
                'product_code': f'ORDER-{order.order_number}',
                'amount': str(order.total_amount),
            }
        })
        return render(request, 'orders/payment_esewa.html', context)

    elif order.payment_method == 'paypal':
        # Prepare PayPal payment
        context.update({
            'paypal_config': {
                'client_id': settings.PAYPAL_CLIENT_ID,
                'currency': 'USD',
                'amount': str(order.total_amount),
                'order_id': order.id,
            }
        })
        return render(request, 'orders/payment_paypal.html', context)

    return render(request, 'orders/payment.html', context)


@login_required
def payment_success(request, order_id):
    """Payment success page"""
    order = get_object_or_404(Order, id=order_id, customer=request.user)

    context = {
        'order': order,
        'order_items': order.items.all(),
    }
    return render(request, 'orders/payment_success.html', context)


@login_required
def esewa_success(request):
    """eSewa payment success callback"""
    # Get eSewa response parameters
    oid = request.GET.get('oid')  # Order ID
    amt = request.GET.get('amt')  # Amount
    refId = request.GET.get('refId')  # eSewa reference ID

    if not all([oid, amt, refId]):
        messages.error(request, 'Invalid payment response from eSewa.')
        return redirect('orders:cart')

    try:
        # Extract order ID from product code
        order_id = oid.replace('ORDER-', '').split('-')[2]  # Assuming format ORDER-YYYYMMDD-XXXXXX
        order = get_object_or_404(Order, order_number=oid.replace('ORDER-', ''), customer=request.user)

        # Verify amount
        if float(amt) != float(order.total_amount):
            messages.error(request, 'Payment amount mismatch.')
            return redirect('orders:order_detail', order_id=order.id)

        # Update order and payment
        order.payment_status = 'paid'
        order.status = 'confirmed'
        order.save()

        # Create/update payment record
        payment, created = Payment.objects.get_or_create(
            order=order,
            payment_method='esewa',
            defaults={
                'amount': order.total_amount,
                'status': 'completed',
                'transaction_id': refId,
            }
        )

        if not created:
            payment.status = 'completed'
            payment.transaction_id = refId
            payment.save()

        messages.success(request, 'Payment successful! Your order has been confirmed.')
        return redirect('orders:payment_success', order_id=order.id)

    except Exception as e:
        messages.error(request, 'Error processing payment. Please contact support.')
        return redirect('orders:cart')


@login_required
def esewa_failure(request):
    """eSewa payment failure callback"""
    messages.error(request, 'Payment failed or was cancelled. Please try again.')
    return redirect('orders:cart')


# AJAX Views
@login_required
def get_cart_count(request):
    """Get cart item count"""
    if request.user.role != 'customer':
        return JsonResponse({'count': 0})

    try:
        cart = Cart.objects.get(customer=request.user)
        return JsonResponse({'count': cart.total_items})
    except Cart.DoesNotExist:
        return JsonResponse({'count': 0})


def debug_user_status(request):
    """Debug view to check user status"""
    return JsonResponse({
        'authenticated': request.user.is_authenticated,
        'username': request.user.username if request.user.is_authenticated else 'Anonymous',
        'role': getattr(request.user, 'role', 'No role') if request.user.is_authenticated else 'No role',
        'is_active': request.user.is_active if request.user.is_authenticated else False,
        'user_id': request.user.id if request.user.is_authenticated else None
    })
