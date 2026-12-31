import shutil
import tempfile
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import Customer

from .models import Order

TEMP_MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class OrderTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = Customer.objects.create_user(email="c@x.com", password="StrongPass#2026", name="C")
        self.data = {
            "title": "Essay",
            "subject": "History",
            "requirements": "1000 words",
            "deadline": (timezone.localdate() + timedelta(days=3)).isoformat(),
        }

    def test_submit_requires_login(self):
        self.assertEqual(self.client.get(reverse("orders:submit")).status_code, 302)

    def test_create_order_with_file(self):
        self.client.force_login(self.user)
        file = SimpleUploadedFile("brief.pdf", b"%PDF-1.4 test")
        response = self.client.post(reverse("orders:submit"), {**self.data, "attachment": file})
        self.assertRedirects(response, reverse("orders:my_orders"))
        order = Order.objects.get()
        self.assertEqual(order.customer, self.user)
        self.assertEqual(order.status, Order.Status.PENDING)
        self.assertTrue(order.attachment.name.endswith(".pdf"))

    def test_past_deadline_rejected(self):
        self.client.force_login(self.user)
        past = (timezone.localdate() - timedelta(days=1)).isoformat()
        response = self.client.post(reverse("orders:submit"), {**self.data, "deadline": past})
        self.assertContains(response, "cannot be in the past")
        self.assertFalse(Order.objects.exists())

    def test_bad_file_type_rejected(self):
        self.client.force_login(self.user)
        file = SimpleUploadedFile("run.exe", b"x")
        self.client.post(reverse("orders:submit"), {**self.data, "attachment": file})
        self.assertFalse(Order.objects.exists())

    def test_my_orders_shows_only_own(self):
        other = Customer.objects.create_user(email="o@x.com", password="StrongPass#2026", name="O")
        Order.objects.create(customer=other, title="Hidden", subject="S", requirements="r", deadline=timezone.localdate())
        Order.objects.create(customer=self.user, title="Mine", subject="S", requirements="r", deadline=timezone.localdate())
        self.client.force_login(self.user)
        response = self.client.get(reverse("orders:my_orders"))
        self.assertContains(response, "Mine")
        self.assertNotContains(response, "Hidden")