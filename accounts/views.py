from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import LoginForm, RegisterForm


def register(request):
    if request.user.is_authenticated:
        return redirect("accounts:my_account")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        send_mail(
            "Welcome to Class Assignment Help",
            f"Hi {user.name},\n\nYour account has been created successfully.",
            None,
            [user.email],
            fail_silently=True,
        )
        messages.success(request, "Registration successful. Welcome!")
        return redirect("dashboard:user_home")
    return render(request, "accounts/register.html", {"form": form})


class CustomerLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        if self.request.user.is_staff:
            return reverse("dashboard:home")

        return reverse("dashboard:user_home")

    def get_default_redirect_url(self):
        if self.request.user.is_staff:
            return reverse("dashboard:home")

        return reverse("dashboard:user_home")




@login_required
def my_account(request):
    return render(request, "accounts/my_account.html", {
        "active": "profile",
    })
