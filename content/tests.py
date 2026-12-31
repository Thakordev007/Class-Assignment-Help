from django.test import TestCase
from django.urls import reverse


class PublicPagesTests(TestCase):
    def test_home_has_all_sections(self):
        response = self.client.get(reverse("content:home"))
        self.assertEqual(response.status_code, 200)
        for section in ("services", "about", "how-it-works", "pricing", "faq", "contact"):
            self.assertContains(response, f'id="{section}"')

    def test_all_public_links_open(self):
        for name in ("content:services", "content:pricing", "content:faq",
                     "accounts:register", "accounts:login"):
            with self.subTest(url=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

class StaticFilesTests(TestCase):
    def test_css_and_images_exist(self):
        from django.contrib.staticfiles import finders
        for path in ("css/style.css", "js/main.js", "images/logo-icon.png"):
            with self.subTest(path=path):
                self.assertIsNotNone(finders.find(path))