from django.test import TestCase
from django.urls import reverse

from accounts.models import Customer

URLS = ["dashboard:home", "dashboard:customers", "dashboard:orders"]


class DashboardTests(TestCase):
    def test_anonymous_redirected_to_login(self):
        for name in URLS:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 302)

    def test_customer_gets_403(self):
        user = Customer.objects.create_user(email="c@x.com", password="StrongPass#2026", name="C")
        self.client.force_login(user)
        for name in URLS:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 403)

    def test_staff_can_open_pages(self):
        staff = Customer.objects.create_user(email="s@x.com", password="StrongPass#2026", name="S", is_staff=True)
        self.client.force_login(staff)
        for name in URLS + ["payments:home"]:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

class DashboardExtraTests(TestCase):
    def test_staff_login_goes_to_dashboard(self):
        Customer.objects.create_user(email="s@x.com", password="StrongPass#2026", name="S", is_staff=True)
        response = self.client.post(reverse("accounts:login"), {"username": "s@x.com", "password": "StrongPass#2026"})
        self.assertRedirects(response, reverse("dashboard:home"))

    def test_orders_status_filter(self):
        staff = Customer.objects.create_user(email="s@x.com", password="StrongPass#2026", name="S", is_staff=True)
        self.client.force_login(staff)
        response = self.client.get(reverse("dashboard:orders"), {"status": "completed"})
        self.assertEqual(response.status_code, 200)