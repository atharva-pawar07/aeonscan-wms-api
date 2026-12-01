from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient

from .models import User


class AdminUserManagementTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="test_admin",
            password="Admin!Pass2026Secure",
            role=User.Role.ADMIN,
        )
        self.technician = User.objects.create_user(
            username="test_technician",
            password="Tech!Pass2026Secure",
            role=User.Role.TECHNICIAN,
        )
        self.auditor = User.objects.create_user(
            username="test_auditor",
            password="Audit!Pass2026Secure",
            role=User.Role.AUDITOR,
        )

        self.client.force_authenticate(user=self.admin)

    def test_admin_can_list_users(self):
        response = self.client.get("/api/auth/users/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_technician_cannot_manage_users(self):
        client = APIClient()
        client.force_authenticate(user=self.technician)

        response = client.get("/api/auth/users/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_auditor_cannot_manage_users(self):
        client = APIClient()
        client.force_authenticate(user=self.auditor)

        response = client.get("/api/auth/users/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_technician(self):
        response = self.client.post(
            "/api/auth/users/",
            {
                "username": "created_technician",
                "password": "R7!mQ2#vL9@pX4$zK8",
                "email": "created@example.com",
                "role": User.Role.TECHNICIAN,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(username="created_technician")
        self.assertTrue(user.check_password("R7!mQ2#vL9@pX4$zK8"))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_admin_cannot_create_another_admin(self):
        response = self.client.post(
            "/api/auth/users/",
            {
                "username": "another_admin",
                "password": "R7!mQ2#vL9@pX4$zK8",
                "role": User.Role.ADMIN,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(username="another_admin").exists())

    def test_admin_can_change_user_role(self):
        response = self.client.patch(
            f"/api/auth/users/{self.technician.pk}/",
            {"role": User.Role.AUDITOR},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.technician.refresh_from_db()
        self.assertEqual(self.technician.role, User.Role.AUDITOR)

    def test_admin_cannot_assign_admin_role(self):
        response = self.client.patch(
            f"/api/auth/users/{self.technician.pk}/",
            {"role": User.Role.ADMIN},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.technician.refresh_from_db()
        self.assertEqual(self.technician.role, User.Role.TECHNICIAN)

    def test_admin_can_reset_user_password(self):
        new_password = "Q8@tN5!wR2#cL7$yP9"

        response = self.client.post(
            f"/api/auth/users/{self.technician.pk}/reset-password/",
            {"password": new_password},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.technician.refresh_from_db()
        self.assertTrue(self.technician.check_password(new_password))

    def test_admin_can_deactivate_user(self):
        response = self.client.post(
            f"/api/auth/users/{self.technician.pk}/deactivate/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.technician.refresh_from_db()
        self.assertFalse(self.technician.is_active)

        login_response = APIClient().post(
            "/api/auth/login/",
            {
                "username": "test_technician",
                "password": "Tech!Pass2026Secure",
            },
            format="json",
        )
        self.assertEqual(
            login_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_admin_cannot_deactivate_own_account(self):
        response = self.client.post(
            f"/api/auth/users/{self.admin.pk}/deactivate/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_admin_cannot_modify_own_account_through_management_api(self):
        response = self.client.patch(
            f"/api/auth/users/{self.admin.pk}/",
            {"first_name": "Changed"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
