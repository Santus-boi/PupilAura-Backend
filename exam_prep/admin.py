
from django.contrib import admin

from .models import (
    Exam,
    ExamSubject,
    ExamYear,
    ExamYearSubject,
    ExamSyllabus,
    SyllabusTopic,
    TopicLesson,
    ExamResource,
    ExamTestSettings,
    ExamQuestion,
    ExamChoice,
    ExamRegistration,
    ExamRegistrationSubject,
    ExamAttempt,
    ExamAnswer,
    LessonProgress,
    TopicProgress,
)


# =========================================================
# REUSABLE ADMIN ACTIONS
# =========================================================

@admin.action(description="Publish selected records")
def publish_selected(modeladmin, request, queryset):
    queryset.update(published=True)


@admin.action(description="Unpublish selected records")
def unpublish_selected(modeladmin, request, queryset):
    queryset.update(published=False)


@admin.action(description="Archive selected examination years")
def archive_years(modeladmin, request, queryset):
    queryset.update(is_archived=True)


@admin.action(description="Restore selected examination years")
def restore_years(modeladmin, request, queryset):
    queryset.update(is_archived=False)


# =========================================================
# INLINES
# =========================================================

class ExamChoiceInline(admin.TabularInline):
    model = ExamChoice
    extra = 4
    fields = ("order", "text", "is_correct")
    ordering = ("order", "id")
    show_change_link = True


class ExamQuestionInline(admin.TabularInline):
    model = ExamQuestion
    extra = 0
    fields = (
        "order",
        "question_number",
        "question_type",
        "difficulty",
        "marks",
        "published",
    )
    ordering = ("order", "question_number")
    show_change_link = True


class ExamTestSettingsInline(admin.StackedInline):
    model = ExamTestSettings
    extra = 0
    max_num = 1
    can_delete = False


class SyllabusTopicInline(admin.TabularInline):
    model = SyllabusTopic
    extra = 0
    fields = (
        "title",
        "order",
        "published",
    )
    ordering = ("order", "title")
    show_change_link = True


class TopicLessonInline(admin.TabularInline):
    model = TopicLesson
    extra = 0
    fields = (
        "title",
        "duration_minutes",
        "order",
        "published",
    )
    ordering = ("order", "title")
    show_change_link = True


class ExamRegistrationSubjectInline(admin.TabularInline):
    model = ExamRegistrationSubject
    extra = 0
    autocomplete_fields = ("year_subject",)
    show_change_link = True


# =========================================================
# EXAMINATION
# =========================================================

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "published",
        "order",
    )

    list_filter = ("published",)

    search_fields = (
        "name",
        "description",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    ordering = ("order", "name")
    actions = (publish_selected, unpublish_selected)


# =========================================================
# GENERAL EXAM SUBJECTS
# =========================================================

@admin.register(ExamSubject)
class ExamSubjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "exam",
        "code",
        "published",
        "order",
    )

    list_filter = (
        "exam",
        "published",
    )

    search_fields = (
        "name",
        "code",
        "exam__name",
    )

    ordering = ("exam", "order", "name")
    list_select_related = ("exam",)
    actions = (publish_selected, unpublish_selected)


# =========================================================
# EXAMINATION YEARS
# =========================================================

@admin.register(ExamYear)
class ExamYearAdmin(admin.ModelAdmin):
    list_display = (
        "year",
        "exam",
        "published",
        "is_archived",
        "subject_selection_required",
        "minimum_subjects",
        "maximum_subjects",
    )

    list_filter = (
        "exam",
        "published",
        "is_archived",
        "subject_selection_required",
    )

    search_fields = ("exam__name", "year")

    ordering = ("-year",)
    list_select_related = ("exam",)

    actions = (
        publish_selected,
        unpublish_selected,
        archive_years,
        restore_years,
    )


# =========================================================
# YEAR-SPECIFIC SUBJECTS
# =========================================================

@admin.register(ExamYearSubject)
class ExamYearSubjectAdmin(admin.ModelAdmin):
    list_display = (
        "subject",
        "year",
        "published",
        "is_compulsory",
        "price",
        "order",
    )

    list_filter = (
        "year__exam",
        "year",
        "published",
        "is_compulsory",
    )

    search_fields = (
        "subject__name",
        "subject__code",
        "year__exam__name",
    )

    autocomplete_fields = ("year", "subject")

    list_select_related = (
        "year",
        "year__exam",
        "subject",
    )

    ordering = ("year__year", "order", "subject__name")
    actions = (publish_selected, unpublish_selected)


# =========================================================
# SYLLABUSES
# =========================================================

@admin.register(ExamSyllabus)
class ExamSyllabusAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "year_subject",
        "version",
        "published",
        "updated_at",
    )

    list_filter = (
        "published",
        "year_subject__year__exam",
        "year_subject__year",
    )

    search_fields = (
        "title",
        "description",
        "year_subject__subject__name",
    )

    autocomplete_fields = ("year_subject",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = (SyllabusTopicInline,)

    list_select_related = (
        "year_subject",
        "year_subject__year",
        "year_subject__subject",
    )

    actions = (publish_selected, unpublish_selected)


# =========================================================
# SYLLABUS TOPICS
# =========================================================

@admin.register(SyllabusTopic)
class SyllabusTopicAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "syllabus",
        "order",
        "published",
    )

    list_filter = (
        "published",
        "syllabus__year_subject__year__exam",
        "syllabus__year_subject__year",
        "syllabus__year_subject__subject",
    )

    search_fields = (
        "title",
        "description",
        "syllabus__title",
    )

    autocomplete_fields = ("syllabus",)

    inlines = (TopicLessonInline,)

    list_select_related = (
        "syllabus",
        "syllabus__year_subject",
    )

    ordering = ("syllabus", "order", "title")
    actions = (publish_selected, unpublish_selected)


# =========================================================
# TOPIC LESSONS
# =========================================================

@admin.register(TopicLesson)
class TopicLessonAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "topic",
        "duration_minutes",
        "published",
        "order",
        "updated_at",
    )

    list_filter = (
        "published",
        "topic__syllabus__year_subject__year__exam",
        "topic__syllabus__year_subject__year",
        "topic__syllabus__year_subject__subject",
    )

    search_fields = (
        "title",
        "introduction",
        "content",
        "topic__title",
    )

    autocomplete_fields = ("topic",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_select_related = (
        "topic",
        "topic__syllabus",
    )

    ordering = ("topic", "order", "title")
    actions = (publish_selected, unpublish_selected)


# =========================================================
# EXAM RESOURCES
# =========================================================

@admin.register(ExamResource)
class ExamResourceAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "exam",
        "subject",
        "year",
        "year_subject",
        "resource_type",
        "published",
        "order",
    )

    list_filter = (
        "exam",
        "subject",
        "year",
        "resource_type",
        "published",
    )

    search_fields = (
        "title",
        "description",
        "content",
        "exam__name",
        "subject__name",
    )

    autocomplete_fields = (
        "exam",
        "subject",
        "year",
        "year_subject",
        "topic",
    )

    ordering = ("order", "title")

    list_select_related = (
        "exam",
        "subject",
        "year",
        "year_subject",
    )

    inlines = (
        ExamTestSettingsInline,
        ExamQuestionInline,
    )

    actions = (publish_selected, unpublish_selected)


# =========================================================
# EXAM TEST SETTINGS
# =========================================================

@admin.register(ExamTestSettings)
class ExamTestSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "resource",
        "duration_minutes",
        "question_limit",
        "pass_mark",
        "randomize_questions",
        "negative_marking",
    )

    list_filter = (
        "randomize_questions",
        "randomize_choices",
        "negative_marking",
        "allow_review",
    )

    search_fields = (
        "resource__title",
        "resource__exam__name",
    )

    autocomplete_fields = ("resource",)


# =========================================================
# EXAM QUESTIONS
# =========================================================

@admin.register(ExamQuestion)
class ExamQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "question_number",
        "resource",
        "topic",
        "question_type",
        "difficulty",
        "marks",
        "published",
        "order",
    )

    list_filter = (
        "question_type",
        "difficulty",
        "published",
        "resource__exam",
        "resource__year",
        "resource__subject",
    )

    search_fields = (
        "question_text",
        "resource__title",
        "topic__title",
    )

    autocomplete_fields = (
        "resource",
        "source_question",
        "topic",
    )

    ordering = (
        "resource",
        "order",
        "question_number",
    )

    list_select_related = (
        "resource",
        "topic",
    )

    inlines = (ExamChoiceInline,)

    actions = (publish_selected, unpublish_selected)


# =========================================================
# EXAM CHOICES
# =========================================================

@admin.register(ExamChoice)
class ExamChoiceAdmin(admin.ModelAdmin):
    list_display = (
        "question",
        "text",
        "is_correct",
        "order",
    )

    list_filter = ("is_correct",)

    search_fields = (
        "text",
        "question__question_text",
    )

    autocomplete_fields = ("question",)

    ordering = ("question", "order")


# =========================================================
# STUDENT REGISTRATIONS
# =========================================================

@admin.register(ExamRegistration)
class ExamRegistrationAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "year",
        "status",
        "registered_at",
    )

    list_filter = (
        "status",
        "year__exam",
        "year",
    )

    search_fields = (
        "student__username",
        "student__email",
        "year__exam__name",
    )

    autocomplete_fields = (
        "student",
        "year",
    )

    readonly_fields = ("registered_at",)

    inlines = (ExamRegistrationSubjectInline,)

    list_select_related = (
        "student",
        "year",
        "year__exam",
    )

    ordering = ("-registered_at",)


@admin.register(ExamRegistrationSubject)
class ExamRegistrationSubjectAdmin(admin.ModelAdmin):
    list_display = (
        "registration",
        "year_subject",
        "selected_at",
    )

    list_filter = (
        "year_subject__year__exam",
        "year_subject__year",
    )

    search_fields = (
        "registration__student__username",
        "year_subject__subject__name",
    )

    autocomplete_fields = (
        "registration",
        "year_subject",
    )

    readonly_fields = ("selected_at",)


# =========================================================
# STUDENT EXAM ATTEMPTS
# =========================================================

@admin.register(ExamAttempt)
class ExamAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "resource",
        "score",
        "total_marks",
        "percentage",
        "passed",
        "completed",
        "started_at",
    )

    list_filter = (
        "passed",
        "completed",
        "resource__exam",
        "resource__year",
    )

    search_fields = (
        "student__username",
        "student__email",
        "resource__title",
    )

    autocomplete_fields = (
        "student",
        "resource",
    )

    readonly_fields = (
        "started_at",
        "submitted_at",
    )

    list_select_related = (
        "student",
        "resource",
    )

    date_hierarchy = "started_at"
    ordering = ("-started_at",)


# =========================================================
# STUDENT EXAM ANSWERS
# =========================================================

@admin.register(ExamAnswer)
class ExamAnswerAdmin(admin.ModelAdmin):
    list_display = (
        "attempt",
        "question",
        "selected_choice",
        "is_correct",
        "marks_awarded",
    )

    list_filter = (
        "is_correct",
        "attempt__resource__exam",
    )

    search_fields = (
        "attempt__student__username",
        "question__question_text",
    )

    autocomplete_fields = (
        "attempt",
        "question",
        "selected_choice",
    )

    list_select_related = (
        "attempt",
        "question",
    )


# =========================================================
# STUDENT LESSON PROGRESS
# =========================================================

@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "lesson",
        "completed",
        "started_at",
        "last_accessed",
    )

    list_filter = (
        "completed",
        "lesson__topic__syllabus__year_subject__year__exam",
    )

    search_fields = (
        "student__username",
        "student__email",
        "lesson__title",
    )

    autocomplete_fields = (
        "student",
        "lesson",
    )

    readonly_fields = (
        "started_at",
        "completed_at",
        "last_accessed",
    )

    list_select_related = (
        "student",
        "lesson",
    )


# =========================================================
# STUDENT TOPIC PROGRESS
# =========================================================

@admin.register(TopicProgress)
class TopicProgressAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "topic",
        "status",
        "started_at",
        "last_accessed",
    )

    list_filter = (
        "status",
        "topic__syllabus__year_subject__year__exam",
    )

    search_fields = (
        "student__username",
        "student__email",
        "topic__title",
    )

    autocomplete_fields = (
        "student",
        "topic",
    )

    readonly_fields = (
        "started_at",
        "completed_at",
        "last_accessed",
    )

    list_select_related = (
        "student",
        "topic",
    )
