from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination

from .models import Task
from .serializers import TaskSerializer


class TaskPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    pagination_class = TaskPagination

    def get_queryset(self):
        queryset = Task.objects.all().order_by("due_date", "id")

        status = self.request.query_params.get("status")
        responsible = self.request.query_params.get("responsible")

        if status:
            valid_statuses = Task.Status.values

            if status not in valid_statuses:
                raise ValidationError({
                    "status": "El estado indicado no es válido."
                })

            queryset = queryset.filter(status=status)

        if responsible:
            queryset = queryset.filter(
                responsible__icontains=responsible.strip()
            )

        return queryset
