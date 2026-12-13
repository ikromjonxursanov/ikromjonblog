from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class CustomUserModelTests(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(
            username="ali", email="ali@example.com", password="parol12345", age=25
        )
        self.assertEqual(user.username, "ali")
        self.assertEqual(user.age, 25)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)

    def test_str_returns_full_name_when_available(self):
        user = User.objects.create_user(
            username="ali", first_name="Ali", last_name="Valiyev", password="parol12345"
        )
        self.assertEqual(str(user), "Ali Valiyev")

    def test_str_falls_back_to_username(self):
        user = User.objects.create_user(username="ali", password="parol12345")
        self.assertEqual(str(user), "ali")


class SignupViewTests(TestCase):
    def test_signup_page_renders(self):
        response = self.client.get(reverse("signup"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "registration/signup.html")

    def test_signup_creates_user_and_redirects_to_login(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "yangi",
                "first_name": "Yangi",
                "last_name": "Foydalanuvchi",
                "email": "yangi@example.com",
                "age": 22,
                "password1": "Qiyin-Parol-123",
                "password2": "Qiyin-Parol-123",
            },
        )
        self.assertRedirects(response, reverse("login"))
        self.assertTrue(User.objects.filter(username="yangi").exists())

    def test_signup_requires_email(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "yangi",
                "password1": "Qiyin-Parol-123",
                "password2": "Qiyin-Parol-123",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)
        self.assertFalse(User.objects.filter(username="yangi").exists())

    def test_authenticated_user_is_redirected_away(self):
        User.objects.create_user(username="ali", password="parol12345")
        self.client.login(username="ali", password="parol12345")
        response = self.client.get(reverse("signup"))
        self.assertRedirects(response, reverse("article_list"))
