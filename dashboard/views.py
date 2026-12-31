from datetime import timedelta
from functools import wraps

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.shortcuts import render,redirect
from django.utils import timezone

from orders.models import Order



STATUS_COLORS = {
    "pending": "#f4a62a",
    "in_progress": "#3b82f6",
    "completed": "#22a06b",
    "cancelled": "#ef5b5b",
}


def staff_required(view):
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper


def _greeting():
    hour = timezone.localtime().hour
    if hour < 12:
        return "Good morning"
    return "Good afternoon" if hour < 17 else "Good evening"


def _customers():
    return get_user_model().objects.filter(is_staff=False)


@staff_required
def home(request):
    today = timezone.localdate()
    week_ago = timezone.now() - timedelta(days=7)

    # Orders per day (last 7 days)
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    rows = (
        Order.objects.filter(created_at__date__gte=days[0])
        .annotate(day=TruncDate("created_at"))
        .order_by()
        .values("day")
        .annotate(total=Count("id"))
    )
    per_day = {row["day"]: row["total"] for row in rows}
    peak = max(per_day.values(), default=0) or 1
    chart_days = [
        {"label": d.strftime("%a"), "date": d.strftime("%d %b"), "count": per_day.get(d, 0),
         "pct": max(round(per_day.get(d, 0) * 100 / peak), 3)}
        for d in days
    ]

    # Orders by status (donut)
    counts = dict(Order.objects.order_by().values_list("status").annotate(c=Count("id")))
    total = sum(counts.values())
    status_stats, parts, start = [], [], 0.0
    for value, label in Order.Status.choices:
        n = counts.get(value, 0)
        status_stats.append({"label": label, "count": n, "color": STATUS_COLORS[value]})
        if n:
            end = start + n * 100 / total
            parts.append(f"{STATUS_COLORS[value]} {start:.2f}% {end:.2f}%")
            start = end
    donut = f"conic-gradient({', '.join(parts)})" if parts else "#e6eeee"

    context = {
        "active": "home",
        "greeting": _greeting(),
        "total_customers": _customers().count(),
        "new_customers": _customers().filter(date_joined__gte=week_ago).count(),
        "total_orders": total,
        "new_orders": Order.objects.filter(created_at__gte=week_ago).count(),
        "pending_orders": counts.get("pending", 0),
        "completed_orders": counts.get("completed", 0),
        "chart_days": chart_days,
        "status_stats": status_stats,
        "donut": donut,
        "recent_orders": Order.objects.select_related("customer")[:6],
        "recent_customers": _customers().order_by("-date_joined")[:5],
    }
    return render(request, "dashboard/home.html", context)


@staff_required
def customers(request):
    customers = _customers().annotate(order_count=Count("orders")).order_by("-date_joined")
    return render(request, "dashboard/customers.html", {"customers": customers, "active": "customers"})


@staff_required
def orders(request):
    current = request.GET.get("status", "")
    orders = Order.objects.select_related("customer")
    if current in Order.Status.values:
        orders = orders.filter(status=current)
    filters = [("", "All")] + list(Order.Status.choices)
    return render(request, "dashboard/orders.html", {
        "orders": orders, "active": "orders", "filters": filters, "current": current,
    })





@login_required
def user_home(request):

    if request.user.is_staff:
        return redirect("dashboard:home")

    user_orders = Order.objects.filter(
        customer=request.user
    )

    total_orders = user_orders.count()

    pending_orders = user_orders.filter(
        status="pending"
    ).count()

    progress_orders = user_orders.filter(
        status="in_progress"
    ).count()

    completed_orders = user_orders.filter(
        status="completed"
    ).count()

    recent_orders = user_orders.order_by(
        "-created_at"
    )[:5]

    context = {
        "active": "home",
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "progress_orders": progress_orders,
        "completed_orders": completed_orders,
        "recent_orders": recent_orders,
    }

    return render(
        request,
        "dashboard/user_home.html",
        context
    )
