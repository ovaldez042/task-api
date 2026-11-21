from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse

from .models import Task


class TaskAPITests(APITestCase):

    def setUp(self):
        self.task = Task.objects.create(
            title="Preparar documentación",
            description="Completar README",
            status=Task.Status.PENDING,
            responsible="Juan",
            due_date="2026-12-15"
        )
        self.list_url = reverse("task-list")
        self.detail_url = reverse(
            "task-detail",
            args=[self.task.id]
        )

    def test_create_task(self):
        data = {
            "title": "Revisar código",
            "description": "Revisar endpoints",
            "status": "pending",
            "responsible": "Carlos",
            "due_date": "2026-12-20"
        }

        response = self.client.post(
            self.list_url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 2)

    def test_list_tasks(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_filter_tasks(self):
        response = self.client.get(
            self.list_url,
            {"status": "pending", "responsible": "Juan"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_update_task(self):
        response = self.client.patch(
            self.detail_url,
            {"status": "in_progress"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.Status.IN_PROGRESS)

    def test_reject_invalid_data(self):
        data = {
            "title": "   ",
            "description": "Prueba",
            "status": "pending",
            "responsible": "Juan",
            "due_date": "2026-12-15"
        }

        response = self.client.post(
            self.list_url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_task(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(id=self.task.id).exists())
    def test_pagination(self):
        for number in range(10):
            Task.objects.create(
                title=f"Tarea {number}",
                responsible="Carlos",
                due_date="2026-12-20"
            )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 11)
        self.assertEqual(len(response.data["results"]), 10)
        self.assertIsNotNone(response.data["next"])

    def test_invalid_status_filter(self):
        response = self.client.get(
            self.list_url,
            {"status": "incorrecto"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
