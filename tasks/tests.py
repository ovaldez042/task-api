
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Task


User = get_user_model()


class AuthenticationTests(APITestCase):

    def setUp(self):
        self.register_url = reverse("register")
        self.token_url = reverse("token_obtain_pair")
        self.refresh_url = reverse("token_refresh")

    def test_register_user(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "River!Stone-2026-Strong",
                "password_confirm": "River!Stone-2026-Strong",
            },
            format="json",
        )
        self.assertNotIn("password", response.data)
        self.assertNotIn("password_confirm", response.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="newuser").exists())

        user = User.objects.get(username="newuser")
        self.assertTrue(user.check_password("River!Stone-2026-Strong"))

    def test_register_rejects_password_mismatch(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "River!Stone-2026-Strong",
                "password_confirm": "Different!Password-2026",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(username="newuser").exists())

    def test_register_rejects_weak_password(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "123",
                "password_confirm": "123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_obtain_jwt_tokens(self):
        User.objects.create_user(
            username="tokenuser",
            password="River!Stone-2026-Strong",
        )

        response = self.client.post(
            self.token_url,
            {
                "username": "tokenuser",
                "password": "River!Stone-2026-Strong",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_refresh_jwt_token(self):
        user = User.objects.create_user(
            username="tokenuser",
            password="River!Stone-2026-Strong",
        )

        token_response = self.client.post(
            self.token_url,
            {
                "username": "tokenuser",
                "password": "River!Stone-2026-Strong",
            },
            format="json",
        )

        refresh_response = self.client.post(
            self.refresh_url,
            {"refresh": token_response.data["refresh"]},
            format="json",
        )

        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_response.data)

    def test_old_refresh_token_is_blacklisted_after_rotation(self):
        User.objects.create_user(
            username="rotationuser",
            password="River!Stone-2026-Strong",
        )

        token_response = self.client.post(
            self.token_url,
            {
                "username": "rotationuser",
                "password": "River!Stone-2026-Strong",
            },
            format="json",
        )

        old_refresh = token_response.data["refresh"]

        first_refresh_response = self.client.post(
            self.refresh_url,
            {"refresh": old_refresh},
            format="json",
        )

        self.assertEqual(
            first_refresh_response.status_code,
            status.HTTP_200_OK,
        )
        self.assertIn("refresh", first_refresh_response.data)

        second_refresh_response = self.client.post(
            self.refresh_url,
            {"refresh": old_refresh},
            format="json",
        )

        self.assertEqual(
            second_refresh_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_jwt_access_token_authenticates_user(self):
        user = User.objects.create_user(
            username="jwtuser",
            password="StrongPassword123!"
        )

        Task.objects.create(
            owner=user,
            title="Tarea protegida",
            description="Acceso mediante JWT",
            status="pending",
            due_date="2026-12-25",
        )

        response = self.client.post(
            reverse("token_obtain_pair"),
            {
                "username": "jwtuser",
                "password": "StrongPassword123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        access_token = response.data["access"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        tasks_response = self.client.get(
            reverse("task-list")
        )

        self.assertEqual(
            tasks_response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            tasks_response.data["count"],
            1,
        )


class TaskAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="juan",
            password="River!Stone-2026-Strong",
        )
        self.other_user = User.objects.create_user(
            username="carlos",
            password="River!Stone-2026-Strong",
        )

        self.task = Task.objects.create(
            owner=self.user,
            title="Preparar documentacion",
            description="Completar README",
            status=Task.Status.PENDING,
            due_date="2026-12-20",
        )

        self.other_task = Task.objects.create(
            owner=self.other_user,
            title="Tarea de otro usuario",
            description="No debe ser visible",
            status=Task.Status.PENDING,
            due_date="2026-12-21",
        )

        self.list_url = reverse("task-list")
        self.detail_url = reverse("task-detail", args=[self.task.id])
        self.other_detail_url = reverse(
            "task-detail",
            args=[self.other_task.id],
        )

        self.client.force_authenticate(user=self.user)

    def test_task_endpoints_require_authentication(self):
        self.client.force_authenticate(user=None)

        responses = [
            self.client.get(self.list_url),
            self.client.get(self.detail_url),
            self.client.post(
                self.list_url,
                {
                    "title": "Tarea no autorizada",
                    "description": "No debe crearse",
                    "status": "pending",
                    "due_date": "2026-12-25",
                },
                format="json",
            ),
            self.client.patch(
                self.detail_url,
                {"title": "Modificacion no autorizada"},
                format="json",
            ),
            self.client.delete(self.detail_url),
        ]

        for response in responses:
            self.assertEqual(
                response.status_code,
                status.HTTP_401_UNAUTHORIZED,
            )

        self.assertTrue(
            Task.objects.filter(id=self.task.id).exists()
        )
        self.assertEqual(Task.objects.count(), 2)


    def test_list_only_own_tasks(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], self.task.id)

    def test_create_task(self):
        data = {
            "title": "Revisar codigo",
            "description": "Revisar endpoints",
            "status": "pending",
            "due_date": "2026-12-25",
            "owner": self.other_user.id,
        }

        response = self.client.post(
            self.list_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        created_task = Task.objects.get(id=response.data["id"])
        self.assertEqual(created_task.owner, self.user)
        self.assertEqual(Task.objects.filter(owner=self.user).count(), 2)

    def test_filter_tasks(self):
        response = self.client.get(
            self.list_url,
            {"status": "pending"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_update_task(self):
        response = self.client.patch(
            self.detail_url,
            {"status": "in_progress"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.Status.IN_PROGRESS)
        self.assertEqual(self.task.owner, self.user)

    def test_reject_invalid_data(self):
        response = self.client.post(
            self.list_url,
            {
                "title": "   ",
                "description": "Prueba",
                "status": "pending",
                "due_date": "2026-12-25",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_task(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(id=self.task.id).exists())

    def test_cannot_retrieve_another_users_task(self):
        response = self.client.get(self.other_detail_url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_update_another_users_task(self):
        response = self.client.patch(
            self.other_detail_url,
            {"title": "Intento de modificacion"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_delete_another_users_task(self):
        response = self.client.delete(self.other_detail_url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Task.objects.filter(id=self.other_task.id).exists())

    def test_pagination(self):
        for number in range(10):
            Task.objects.create(
                owner=self.user,
                title=f"Tarea {number}",
                due_date="2026-12-25",
            )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 11)
        self.assertEqual(len(response.data["results"]), 10)
        self.assertIsNotNone(response.data["next"])

    def test_invalid_status_filter(self):
        response = self.client.get(
            self.list_url,
            {"status": "incorrecto"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_cannot_replace_another_users_task(self):
        response = self.client.put(
            self.other_detail_url,
            {
                "title": "Intento de reemplazo",
                "description": "No autorizado",
                "status": "done",
                "due_date": "2026-12-30",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.other_task.refresh_from_db()
        self.assertEqual(self.other_task.title, "Tarea de otro usuario")

    def test_pagination_enforces_maximum_page_size(self):
        for number in range(54):
            Task.objects.create(
                owner=self.user,
                title=f"Tarea adicional {number}",
                due_date="2026-12-25",
            )

        response = self.client.get(
            self.list_url,
            {"page_size": 100},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 55)
        self.assertEqual(len(response.data["results"]), 50)
