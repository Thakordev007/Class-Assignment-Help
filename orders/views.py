from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import OrderForm



@login_required
def submit_order(request):
    form = OrderForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        order = form.save(commit=False)
        order.customer = request.user
        order.save()
        messages.success(request, "Your order has been submitted.")
        return redirect("orders:my_orders")

    return render(request, "orders/order_form.html", {
        "form": form,
        "active": "submit",
    })


@login_required
def my_orders(request):
    return render(request, "orders/my_orders.html", {
        "orders": request.user.orders.all(),
        "active": "orders",
    })
