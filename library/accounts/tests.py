from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User

PASSWORD = "correct-horse-battery"


class AccountsTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("reader", "reader@example.com", PASSWORD)

    def sign_in(self):
        response = self.client.post(
            reverse("token"), {"username": "reader", "password": PASSWORD}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        return response.data["refresh"]

    def register(self, **changes):
        data = {
            "username": "new",
            "email": "new@example.com",
            "password": PASSWORD,
            "password2": PASSWORD,
            **changes,
        }
        return self.client.post(reverse("register"), data)

    def test_register(self):
        response = self.register()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)
        self.assertTrue(User.objects.get(username="new").check_password(PASSWORD))

    def test_register_refuses_bad_data(self):
        for changes, field in (
            ({"password2": "different"}, "password"),
            ({"password": "123", "password2": "123"}, "password"),
            ({"email": "reader@example.com"}, "email"),
            ({"username": "reader"}, "username"),
        ):
            with self.subTest(field=field, **changes):
                response = self.register(**changes)
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(field, response.data)

    def test_nobody_registers_as_staff(self):
        self.register(is_staff=True, is_superuser=True)
        self.assertFalse(User.objects.get(username="new").is_staff)

    def test_profile_needs_a_token(self):
        self.assertEqual(
            self.client.get(reverse("profile")).status_code, status.HTTP_401_UNAUTHORIZED
        )
        self.sign_in()
        self.assertEqual(self.client.get(reverse("profile")).data["username"], "reader")

    def test_logout_blacklists_the_refresh_token(self):
        refresh = self.sign_in()
        response = self.client.post(reverse("logout"), {"refresh": refresh})
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        response = self.client.post(reverse("token-refresh"), {"refresh": refresh})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_refuses_a_bad_token(self):
        for data in ({}, {"refresh": "not-a-token"}):
            response = self.client.post(reverse("logout"), data)
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
