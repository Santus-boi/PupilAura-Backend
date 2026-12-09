
from django.contrib import admin, messages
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
    LessonSection,
    LessonImage,
    LessonTableColumn,
    LessonTableRow,
    LessonTableCell,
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

@admin.action(description="Publish selected lessons (requires main image)")
def publish_lessons(modeladmin, request, queryset):
    published_count = 0
    skipped_count = 0

    for lesson in queryset:
        if not lesson.main_image:
            skipped_count += 1
            continue

        lesson.published = True
        lesson.save(update_fields=["published"])
        published_count += 1

    if published_count:
        modeladmin.message_user(
            request,
            f"{published_count} lesson(s) published successfully."
        )

    if skipped_count:
        modeladmin.message_user(
            request,
            f"{skipped_count} lesson(s) skipped because they have no main image.",
            level=messages.WARNING,
        )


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
    fields = (
        "order",
        "text",
        "is_correct",
    )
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
class LessonSectionInline(admin.StackedInline):
    model = LessonSection
    extra = 0
    fields = (
        "section_type",
        "title",
        "content",
        "order",
    )
    ordering = ("order", "id")
    show_change_link = True


class LessonImageInline(admin.TabularInline):
    model = LessonImage
    extra = 0
    fields = (
        "section",
        "image",
        "caption",
        "alt_text",
        "order",
    )
    ordering = ("order", "id")
@admin.register(LessonSection)
class LessonSectionAdmin(admin.ModelAdmin):
    list_display = (
        "lesson",
        "section_type",
        "title",
        "order",
    )

    list_filter = ("section_type",)

    search_fields = (
        "lesson__title",
        "title",
        "content",
    )

    autocomplete_fields = ("lesson",)

@admin.register(LessonTableColumn)
class LessonTableColumnAdmin(admin.ModelAdmin):
    list_display = ("heading", "section", "order")
    list_filter = ("section__section_type",)
    search_fields = ("heading", "section__lesson__title")
    autocomplete_fields = ("section",)


@admin.register(LessonTableRow)
class LessonTableRowAdmin(admin.ModelAdmin):
    list_display = ("section", "order")
    search_fields = ("section__lesson__title",)
    autocomplete_fields = ("section",)


@admin.register(LessonTableCell)
class LessonTableCellAdmin(admin.ModelAdmin):
    list_display = ("row", "column", "content")
    search_fields = (
        "row__section__lesson__title",
        "column__heading",
        "content",
    )
    autocomplete_fields = ("row", "column")

class ExamRegistrationSubjectInline(admin.TabularInline):
    model = ExamRegistrationSubject
    extra = 0
    autocomplete_fields = ("year_subject",)
    show_change_link = True


# =========================================================
# EXAMINATIONS
# =========================================================

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "price",
        "published",
        "order",
    )

    list_filter = (
        "published",
    )

    search_fields = (
        "name",
        "description",
    )

    prepopulated_fields = {
        "slug": ("name",),
    }

    ordering = (
        "order",
        "name",
    )

    list_per_page = 50

    actions = (
        publish_selected,
        unpublish_selected,
    )


# =========================================================
# GENERAL EXAM SUBJECTS
# =========================================================

@admin.register(ExamSubject)
class ExamSubjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "exam",
        "code",
        "price",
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

    ordering = (
        "exam",
        "order",
        "name",
    )

    list_select_related = (
        "exam",
    )

    list_per_page = 50

    actions = (
        publish_selected,
        unpublish_selected,
    )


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

    search_fields = (
        "exam__name",
    )

    ordering = (
        "-year",
        "exam__name",
    )

    list_select_related = (
        "exam",
    )

    list_per_page = 50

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

    autocomplete_fields = (
        "year",
        "subject",
    )

    list_select_related = (
        "year",
        "year__exam",
        "subject",
    )

    ordering = (
        "year__year",
        "order",
        "subject__name",
    )

    list_per_page = 50

    actions = (
        publish_selected,
        unpublish_selected,
    )


# =========================================================
# EXAMINATION SYLLABUSES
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
        "year_subject__year__exam__name",
    )

    autocomplete_fields = (
        "year_subject",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = (
        SyllabusTopicInline,
    )

    list_select_related = (
        "year_subject",
        "year_subject__year",
        "year_subject__subject",
    )

    ordering = (
        "year_subject__subject__name",
    )

    actions = (
        publish_selected,
        unpublish_selected,
    )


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
        "updated_at",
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
        "learning_objectives",
        "syllabus__title",
    )

    autocomplete_fields = (
        "syllabus",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = (
        TopicLessonInline,
    )

    list_select_related = (
        "syllabus",
        "syllabus__year_subject",
        "syllabus__year_subject__year",
        "syllabus__year_subject__subject",
    )

    ordering = (
        "syllabus",
        "order",
        "title",
    )

    actions = (
        publish_selected,
        unpublish_selected,
    )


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
        "topic__syllabus__title",
    )

    autocomplete_fields = (
        "topic",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Lesson Information",
            {
                "fields": (
                    "topic",
                    "title",
                    "duration_minutes",
                    "order",
                    "published",
                )
            },
        ),
        (
            "Lesson Content",
            {
               "fields": (
                    "introduction",
                    "content",
                    "main_image",
                    "structured_content",
                )
            },
        ),
        (
            "Additional Learning Materials",
            {
                "fields": (
                    "video_url",
                    "file",
                )
            },
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    list_select_related = (
        "topic",
        "topic__syllabus",
        "topic__syllabus__year_subject",
    )

    ordering = (
        "topic",
        "order",
        "title",
    )

    actions = (
        publish_lessons,
        unpublish_selected,
    )
     
    inlines = (
        LessonSectionInline,
        LessonImageInline,
    )


# =========================================================
# EXAMINATION RESOURCES
# =========================================================

@admin.register(ExamResource)
class ExamResourceAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "exam",
        "subject",
        "year",
        "resource_type",
        "price",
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
        "year_subject__subject__name",
        "topic__title",
    )

    autocomplete_fields = (
        "exam",
        "subject",
        "year",
        "year_subject",
        "topic",
    )

    fieldsets = (
        (
            "Resource Classification",
            {
                "fields": (
                    "exam",
                    "year",
                    "subject",
                    "year_subject",
                    "topic",
                    "resource_type",
                )
            },
        ),
        (
            "Resource Information",
            {
                "fields": (
                    "title",
                    "description",
                    "price",
                    "published",
                    "order",
                )
            },
        ),
        (
            "Resource Content",
            {
                "fields": (
                    "content",
                    "structured_content",
                )
            },
        ),
        (
            "Additional Materials",
            {
                "fields": (
                    "file",
                    "video_url",
                )
            },
        ),
    )

    ordering = (
        "exam",
        "year",
        "subject",
        "order",
        "title",
    )

    list_select_related = (
        "exam",
        "subject",
        "year",
        "year_subject",
        "topic",
    )

    list_per_page = 50

    inlines = (
        ExamTestSettingsInline,
        ExamQuestionInline,
    )

    actions = (
        publish_selected,
        unpublish_selected,
    )


# =========================================================
# CBT TEST SETTINGS
# =========================================================

@admin.register(ExamTestSettings)
class ExamTestSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "resource",
        "duration_minutes",
        "question_limit",
        "pass_mark",
        "randomize_questions",
        "randomize_choices",
        "negative_marking",
        "allow_review",
    )

    list_filter = (
        "randomize_questions",
        "randomize_choices",
        "negative_marking",
        "allow_review",
        "show_answers_after_submit",
    )

    search_fields = (
        "resource__title",
        "resource__exam__name",
        "resource__subject__name",
    )

    autocomplete_fields = (
        "resource",
    )

    list_select_related = (
        "resource",
        "resource__exam",
    )


# =========================================================
# EXAM QUESTIONS
# =========================================================

@admin.register(ExamQuestion)
class ExamQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "question_number",
        "resource",
        "source_question",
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
        "resource__resource_type",
    )

    search_fields = (
        "question_text",
        "correct_answer",
        "explanation",
        "solution",
        "resource__title",
        "topic__title",
    )

    autocomplete_fields = (
        "resource",
        "source_question",
        "topic",
    )

    fieldsets = (
        (
            "Question Classification",
            {
                "fields": (
                    "resource",
                    "source_question",
                    "topic",
                    "question_number",
                    "question_type",
                    "difficulty",
                    "marks",
                    "order",
                    "published",
                )
            },
        ),
        (
            "Question Content",
            {
                "fields": (
                    "question_text",
                    "image",
                )
            },
        ),
        (
            "Answer and Explanation",
            {
                "fields": (
                    "correct_answer",
                    "explanation",
                    "solution",
                )
            },
        ),
    )

    ordering = (
        "resource",
        "order",
        "question_number",
    )

    list_select_related = (
        "resource",
        "resource__exam",
        "resource__subject",
        "resource__year",
        "source_question",
        "topic",
    )

    list_per_page = 50

    inlines = (
        ExamChoiceInline,
    )

    actions = (
        publish_selected,
        unpublish_selected,
    )


# =========================================================
# EXAM QUESTION CHOICES
# =========================================================

@admin.register(ExamChoice)
class ExamChoiceAdmin(admin.ModelAdmin):
    list_display = (
        "question",
        "text",
        "is_correct",
        "order",
    )

    list_filter = (
        "is_correct",
        "question__question_type",
        "question__resource__exam",
    )

    search_fields = (
        "text",
        "question__question_text",
        "question__resource__title",
    )

    autocomplete_fields = (
        "question",
    )

    list_select_related = (
        "question",
        "question__resource",
    )

    ordering = (
        "question",
        "order",
    )


# =========================================================
# STUDENT EXAM REGISTRATIONS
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

    readonly_fields = (
        "registered_at",
    )

    inlines = (
        ExamRegistrationSubjectInline,
    )

    list_select_related = (
        "student",
        "year",
        "year__exam",
    )

    ordering = (
        "-registered_at",
    )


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
        "registration__student__email",
        "year_subject__subject__name",
    )

    autocomplete_fields = (
        "registration",
        "year_subject",
    )

    readonly_fields = (
        "selected_at",
    )

    list_select_related = (
        "registration",
        "year_subject",
        "year_subject__subject",
    )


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
        "resource__exam",
    )

    date_hierarchy = "started_at"

    ordering = (
        "-started_at",
    )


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
        "question__resource__title",
    )

    autocomplete_fields = (
        "attempt",
        "question",
        "selected_choice",
    )

    list_select_related = (
        "attempt",
        "question",
        "selected_choice",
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
        "completed_at",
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
        "lesson__topic",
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
        "completed_at",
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
        "topic__syllabus",
    )
