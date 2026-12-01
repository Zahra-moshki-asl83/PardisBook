from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountTests(TestCase):
    def test_register_creates_member_and_logs_in(self):
        r = self.client.post(reverse("accounts:register"), {
            "username": "newuser", "first_name": "A", "last_name": "B", "email": "a@b.com",
            "password1": "StrongTestPass123!", "password2": "StrongTestPass123!"})
        self.assertEqual(r.status_code, 302)
        u = User.objects.get(username="newuser")
        self.assertFalse(u.is_staff)
        self.assertIn("_auth_user_id", self.client.session)

    def test_register_rejects_duplicate_email(self):
        User.objects.create_user("x", email="a@b.com", password="StrongTestPass123!")
        r = self.client.post(reverse("accounts:register"), {
            "username": "y", "first_name": "A", "last_name": "B", "email": "A@B.com",
            "password1": "StrongTestPass123!", "password2": "StrongTestPass123!"})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username="y").exists())

    def test_member_list_staff_only(self):
        User.objects.create_user("m", password="StrongTestPass123!")
        staff = User.objects.create_user("s", password="StrongTestPass123!", is_staff=True)
        self.assertEqual(self.client.get(reverse("accounts:members")).status_code, 302)
        self.client.force_login(User.objects.get(username="m"))
        self.assertEqual(self.client.get(reverse("accounts:members")).status_code, 403)
        self.client.force_login(staff)
        r = self.client.get(reverse("accounts:members"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual([m.username for m in r.context["members"]], ["m"])

    def test_login_logout(self):
        User.objects.create_user("m", password="StrongTestPass123!")
        r = self.client.post(reverse("accounts:login"), {"username": "m", "password": "StrongTestPass123!"})
        self.assertEqual(r.status_code, 302)
        self.client.post(reverse("accounts:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)
