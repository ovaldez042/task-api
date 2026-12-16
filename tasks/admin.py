from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "owner",
        "status",
        "due_date",
    )
    list_filter = (
        "status",
        "due_date",
    )
    search_fields = (
        "title",
        "description",
        "owner__username",
        "owner__email",
    )
    ordering = (
        "due_date",
        "id",
    )
    list_select_related = ("owner",)
    readonly_fields = ("owner",)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.owner = request.user

        super().save_model(request, obj, form, change)
