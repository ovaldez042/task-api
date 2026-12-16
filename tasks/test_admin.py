from datetime import date

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase

from .admin import TaskAdmin
from .models import Task


User = get_user_model()


class AdminTaskOwnershipTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.admin_user = User.objects.create_user(
            username="admin_test",
            password="test-password-123",
        )
        self.other_user = User.objects.create_user(
            username="other_test",
            password="test-password-123",
        )
        self.task_admin = TaskAdmin(Task, admin.site)

    def test_new_task_is_assigned_to_admin_user(self):
        request = self.factory.post("/admin/tasks/task/add/")
        request.user = self.admin_user

        task = Task(
            title="Admin-created task",
            due_date=date(2026, 12, 31),
        )

        self.task_admin.save_model(request, task, None, False)

        self.assertEqual(task.owner, self.admin_user)

    def test_editing_task_preserves_original_owner(self):
        task = Task.objects.create(
            title="Existing task",
            owner=self.other_user,
            due_date=date(2026, 12, 31),
        )

        request = self.factory.post(f"/admin/tasks/task/{task.pk}/change/")
        request.user = self.admin_user

        task.title = "Updated task"

        self.task_admin.save_model(request, task, None, True)

        task.refresh_from_db()

        self.assertEqual(task.owner, self.other_user)
        self.assertEqual(task.title, "Updated task")
