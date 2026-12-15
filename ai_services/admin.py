
from django.contrib import admin

from .models import (
    AICallLog,
    TutorConversation,
    TutorMessage,
)


@admin.register(AICallLog)
class AICallLogAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "feature",
        "user",
        "provider",
        "model",
        "success",
        "cost_estimate",
        "duration_ms",
    )

    list_filter = (
        "feature",
        "provider",
        "success",
        "created_at",
    )

    search_fields = (
        "user__email",
        "model",
        "error_message",
    )

    readonly_fields = (
        "id",
        "user",
        "feature",
        "provider",
        "model",
        "prompt_tokens",
        "completion_tokens",
        "cost_estimate",
        "success",
        "error_message",
        "duration_ms",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


class TutorMessageInline(admin.TabularInline):
    model = TutorMessage
    extra = 0
    can_delete = False
    show_change_link = True

    fields = (
        "created_at",
        "role",
        "content",
    )

    readonly_fields = (
        "created_at",
        "role",
        "content",
    )

    ordering = ("created_at",)

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(TutorConversation)
class TutorConversationAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "user",
        "context",
        "subject",
        "is_archived",
        "message_count",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "context",
        "is_archived",
        "created_at",
        "updated_at",
    )

    search_fields = (
        "title",
        "user__email",
        "subject",
        "context_label",
        "class_level",
    )

    readonly_fields = (
        "id",
        "user",
        "created_at",
        "updated_at",
        "message_count",
    )

    fieldsets = (
        (
            "Conversation",
            {
                "fields": (
                    "id",
                    "user",
                    "title",
                    "context",
                    "context_label",
                    "subject",
                    "class_level",
                    "is_archived",
                ),
            },
        ),
        (
            "Statistics",
            {
                "fields": (
                    "message_count",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

    inlines = (TutorMessageInline,)

    def message_count(self, obj):
        return obj.message_count

    message_count.short_description = "Messages"


@admin.register(TutorMessage)
class TutorMessageAdmin(admin.ModelAdmin):
    list_display = (
        "conversation",
        "role",
        "created_at",
    )

    list_filter = (
        "role",
        "created_at",
    )

    search_fields = (
        "content",
        "conversation__title",
        "conversation__user__email",
    )

    readonly_fields = (
        "id",
        "conversation",
        "role",
        "content",
        "metadata",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
