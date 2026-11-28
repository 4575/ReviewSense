
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Product


class ProductAccessTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username="user1",
            password="testpassword123"
        )

        self.user2 = User.objects.create_user(
            username="user2",
            password="testpassword123"
        )

        self.product = Product.objects.create(
            owner=self.user1,
            name="Test Product",
            description="A test product"
        )

    def test_user_can_view_own_product(self):
        self.client.login(
            username="user1",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("product_detail", args=[self.product.id])
        )

        self.assertEqual(response.status_code, 200)

    def test_user_cannot_view_another_users_product(self):
        self.client.login(
            username="user2",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("product_detail", args=[self.product.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 302)


    def test_user_cannot_edit_another_users_product(self):
        self.client.login(
            username="user2",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("edit_product", args=[self.product.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_user_cannot_delete_another_users_product(self):
        self.client.login(
            username="user2",
            password="testpassword123"
        )

        response = self.client.post(
            reverse("delete_product", args=[self.product.id])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Product.objects.filter(id=self.product.id).exists()
        )

