from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import Customer

VALID = {
    "name": "Test User",
    "email": "test@example.com",
    "contact_number": "9876543210",
    "password1": "StrongPass#2026",
    "password2": "StrongPass#2026",
}


class AccountTests(TestCase):
    def test_register_creates_customer_and_logs_in(self):
        response = self.client.post(reverse("accounts:register"), VALID)
        self.assertRedirects(response, reverse("accounts:my_account"))
        self.assertTrue(Customer.objects.filter(email="test@example.com").exists())
        self.assertEqual(len(mail.outbox), 1)

    def test_register_rejects_password_mismatch(self):
        response = self.client.post(reverse("accounts:register"), {**VALID, "password2": "Different#123"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Customer.objects.exists())

    def test_register_rejects_bad_contact_number(self):
        response = self.client.post(reverse("accounts:register"), {**VALID, "contact_number": "abc"})
        self.assertContains(response, "valid contact number")

    def test_login_and_logout(self):
        Customer.objects.create_user(email="a@b.com", password="StrongPass#2026", name="A")
        response = self.client.post(reverse("accounts:login"), {"username": "a@b.com", "password": "StrongPass#2026"})
        self.assertRedirects(response, reverse("accounts:my_account"))
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("content:home"))

    def test_login_wrong_password(self):
        Customer.objects.create_user(email="a@b.com", password="StrongPass#2026", name="A")
        response = self.client.post(reverse("accounts:login"), {"username": "a@b.com", "password": "wrong"})
        self.assertEqual(response.status_code, 200)

    def test_my_account_requires_login(self):
        response = self.client.get(reverse("accounts:my_account"))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('accounts:my_account')}")