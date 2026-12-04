
from django.contrib import admin

from .models import (
    NurseryClass,
    NurseryEnrollment,
    NurserySubject,
    NurseryTerm,
    NurseryWeek,
    NurseryCurriculumLesson,
    NurseryGame,
    NurseryLesson,
    NurseryProgress,
    NurseryStory,
)


# ============================================================
# INDEPENDENT NURSERY CLASS MANAGEMENT
# ============================================================

@admin.register(NurseryClass)
class NurseryClassAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "class_type",
        "min_age",
        "max_age",
        "is_active",
        "order",
    )
    list_filter = ("class_type", "is_active")
    search_fields = ("name", "description")
    list_editable = ("is_active", "order")
    ordering = ("order", "name")


@admin.register(NurseryEnrollment)
class NurseryEnrollmentAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "nursery_class",
        "is_active",
        "enrolled_at",
    )
    list_filter = ("nursery_class", "is_active")
    search_fields = (
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
    )
    readonly_fields = ("enrolled_at",)
    autocomplete_fields = ("user",)


# ============================================================
# INDEPENDENT CURRICULUM MANAGEMENT
# ============================================================

class NurseryTermInline(admin.TabularInline):
    model = NurseryTerm
    extra = 0
    fields = ("name", "term_type", "order")
    show_change_link = True


@admin.register(NurserySubject)
class NurserySubjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "nursery_class",
        "is_active",
        "order",
    )
    list_filter = ("nursery_class", "is_active")
    search_fields = ("name", "description")
    list_editable = ("is_active", "order")
    inlines = (NurseryTermInline,)
    ordering = ("nursery_class__order", "order", "name")


class NurseryWeekInline(admin.TabularInline):
    model = NurseryWeek
    extra = 0
    fields = ("number", "title")
    show_change_link = True


@admin.register(NurseryTerm)
class NurseryTermAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "nursery_subject",
        "term_type",
        "order",
    )
    list_filter = (
        "term_type",
        "nursery_subject__nursery_class",
    )
    search_fields = (
        "name",
        "nursery_subject__name",
    )
    inlines = (NurseryWeekInline,)
    ordering = (
        "nursery_subject__nursery_class__order",
        "nursery_subject__order",
        "order",
    )


class NurseryCurriculumLessonInline(admin.TabularInline):
    model = NurseryCurriculumLesson
    extra = 0
    fields = ("title", "order", "published")
    show_change_link = True


@admin.register(NurseryWeek)
class NurseryWeekAdmin(admin.ModelAdmin):
    list_display = (
        "number",
        "title",
        "nursery_term",
    )
    list_filter = (
        "nursery_term__term_type",
        "nursery_term__nursery_subject__nursery_class",
    )
    search_fields = (
        "title",
        "overview",
        "nursery_term__nursery_subject__name",
    )
    inlines = (NurseryCurriculumLessonInline,)
    ordering = (
        "nursery_term__nursery_subject__nursery_class__order",
        "nursery_term__order",
        "number",
    )


@admin.register(NurseryCurriculumLesson)
class NurseryCurriculumLessonAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "nursery_week",
        "published",
        "order",
        "updated_at",
    )
    list_filter = (
        "published",
        "nursery_week__nursery_term__term_type",
        "nursery_week__nursery_term__nursery_subject__nursery_class",
    )
    search_fields = (
        "title",
        "description",
        "content",
        "objectives",
    )
    list_editable = ("published", "order")
    readonly_fields = ("created_at", "updated_at")
    ordering = (
        "nursery_week__nursery_term__nursery_subject__nursery_class__order",
        "nursery_week__nursery_term__order",
        "nursery_week__number",
        "order",
    )


# ============================================================
# LEGACY NURSERY CONTENT
# Retained to protect existing content during migration.
# ============================================================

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
    list_filter = (
        "published",
        "school_classes",
        "nursery_classes",
    )
    search_fields = ("title", "summary", "content")
    list_editable = ("published", "order")
    filter_horizontal = (
        "school_classes",
        "nursery_classes",
    )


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
    list_filter = (
        "category",
        "published",
        "school_classes",
        "nursery_classes",
    )
    search_fields = ("title", "description", "game_key")
    list_editable = ("published", "order")
    filter_horizontal = (
        "school_classes",
        "nursery_classes",
    )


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
