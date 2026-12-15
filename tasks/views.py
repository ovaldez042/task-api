
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.generics import CreateAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny

from .models import Task
from .serializers import RegisterSerializer, TaskSerializer


class TaskPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    pagination_class = TaskPagination

    def get_queryset(self):
        queryset = Task.objects.filter(
            owner=self.request.user
        ).order_by("due_date", "id")

        status = self.request.query_params.get("status")

        if status:
            valid_statuses = Task.Status.values

            if status not in valid_statuses:
                raise ValidationError({
                    "status": "El estado indicado no es válido."
                })

            queryset = queryset.filter(status=status)

        return queryset

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class RegisterView(CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
