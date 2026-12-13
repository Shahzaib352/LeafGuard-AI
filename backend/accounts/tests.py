from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class UserModelTests(TestCase):
    def test_create_user_with_email(self):
        user = User.objects.create_user(
            email="Farmer@Example.com", password="StrongPass123", full_name="Test Farmer"
        )
        self.assertEqual(user.email, "farmer@example.com")
        self.assertTrue(user.check_password("StrongPass123"))
        self.assertEqual(user.role, User.Role.FARMER)
        self.assertEqual(user.preferred_language, User.Language.ENGLISH)
        self.assertFalse(user.is_email_verified)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)

    def test_create_superuser_is_admin(self):
        admin = User.objects.create_superuser(
            email="admin@example.com", password="StrongPass123", full_name="Admin"
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertEqual(admin.role, User.Role.ADMIN)

    def test_email_is_required(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="StrongPass123", full_name="No Email")
