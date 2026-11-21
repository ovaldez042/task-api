from django.db import models


class Task(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        IN_PROGRESS = "in_progress", "En curso"
        DONE = "done", "Hecha"

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    responsible = models.CharField(max_length=100)
    due_date = models.DateField()

    def __str__(self):
        return self.title
