
from django.contrib import admin

from .models import (
    NurseryGame,
    NurseryLesson,
    NurseryProgress,
    NurseryStory,
)


@admin.register(NurseryLesson)
class NurseryLessonAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "school_class",
        "published",
        "order",
        "updated_at",
    )
    list_filter = ("school_class", "published")
    search_fields = ("title", "description", "content")
    list_editable = ("published", "order")
    ordering = ("school_class", "order")


@admin.register(NurseryStory)
class NurseryStoryAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "published",
        "order",
        "updated_at",
    )
    list_filter = ("published", "school_classes")
    search_fields = ("title", "summary", "content")
    list_editable = ("published", "order")
    filter_horizontal = ("school_classes",)


@admin.register(NurseryGame)
class NurseryGameAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "min_age",
        "max_age",
        "published",
        "order",
    )
    list_filter = ("category", "published", "school_classes")
    search_fields = ("title", "description", "game_key")
    list_editable = ("published", "order")
    filter_horizontal = ("school_classes",)


@admin.register(NurseryProgress)
class NurseryProgressAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "lesson",
        "story",
        "game",
        "completed",
        "score",
        "updated_at",
    )
    list_filter = ("completed", "created_at")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at", "updated_at")
