from rest_framework import serializers

from .models import Task


class TaskSerializer(serializers.ModelSerializer):

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "responsible",
            "due_date",
        ]
        read_only_fields = ["id"]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "El título no puede estar vacío."
            )
        return value.strip()

    def validate_responsible(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "El responsable no puede estar vacío."
            )
        return value.strip()
