
import uuid

from django.conf import settings
from django.db import models


class AICallLog(models.Model):
    FEATURE_LESSON = "lesson"
    FEATURE_QUIZ = "quiz"
    FEATURE_FLASHCARDS = "flashcards"
    FEATURE_SUMMARY = "summary"
    FEATURE_EXAM_QUESTIONS = "exam_questions"
    FEATURE_EXAM_RESOURCES = "exam_resource"
    FEATURE_AI_TUTOR = "ai_tutor"

    FEATURE_CHOICES = [
        (FEATURE_LESSON, "Lesson Generator"),
        (FEATURE_QUIZ, "Quiz Generator"),
        (FEATURE_FLASHCARDS, "Flashcards"),
        (FEATURE_SUMMARY, "Summary"),
        (FEATURE_EXAM_QUESTIONS, "Exam Questions"),
        (FEATURE_EXAM_RESOURCES, "Exam Resource Generator"),
        (FEATURE_AI_TUTOR, "AI Tutor"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_calls",
    )
    feature = models.CharField(
        max_length=32,
        choices=FEATURE_CHOICES,
        db_index=True,
    )
    provider = models.CharField(max_length=32)
    model = models.CharField(max_length=64)
    prompt_tokens = models.PositiveIntegerField(default=0)
    completion_tokens = models.PositiveIntegerField(default=0)
    cost_estimate = models.DecimalField(
        max_digits=10,
        decimal_places=6,
        null=True,
        blank=True,
    )
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    duration_ms = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.get_feature_display()} · "
            f"{self.created_at:%Y-%m-%d %H:%M}"
        )


class TutorConversation(models.Model):
    """
    A persistent AI Tutor conversation owned by one student.

    Conversations can be started from any PupilAura learning module.
    """

    CONTEXT_GENERAL = "general"
    CONTEXT_TECH = "tech"
    CONTEXT_EXAM_PREP = "exam_prep"
    CONTEXT_SCHOOL = "school"

    CONTEXT_CHOICES = [
        (CONTEXT_GENERAL, "General Learning"),
        (CONTEXT_TECH, "Technology Academy"),
        (CONTEXT_EXAM_PREP, "Exam Preparation"),
        (CONTEXT_SCHOOL, "School Learning"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tutor_conversations",
    )

    title = models.CharField(
        max_length=160,
        default="New conversation",
    )

    context = models.CharField(
        max_length=30,
        choices=CONTEXT_CHOICES,
        default=CONTEXT_GENERAL,
        db_index=True,
    )

    context_label = models.CharField(
        max_length=120,
        blank=True,
        help_text="Optional course, topic, class or learning module name.",
    )

    subject = models.CharField(
        max_length=120,
        blank=True,
    )

    class_level = models.CharField(
        max_length=80,
        blank=True,
    )

    is_archived = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(
        auto_now=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-updated_at"]
        indexes = [
            models.Index(
                fields=["user", "is_archived", "-updated_at"],
                name="tutor_user_archive_idx",
            ),
            models.Index(
                fields=["user", "context", "-updated_at"],
                name="tutor_user_context_idx",
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.user})"

    @property
    def message_count(self):
        return self.messages.count()

    @property
    def last_message(self):
        return self.messages.order_by("-created_at").first()


class TutorMessage(models.Model):
    """
    A single message belonging to a TutorConversation.
    """

    ROLE_USER = "user"
    ROLE_ASSISTANT = "assistant"

    ROLE_CHOICES = [
        (ROLE_USER, "Student"),
        (ROLE_ASSISTANT, "AI Tutor"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    conversation = models.ForeignKey(
        TutorConversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )

    role = models.CharField(
        max_length=12,
        choices=ROLE_CHOICES,
        db_index=True,
    )

    content = models.TextField()

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(
                fields=["conversation", "created_at"],
                name="tutor_msg_conv_time_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.get_role_display()} message "
            f"in {self.conversation_id}"
        )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        TutorConversation.objects.filter(
            pk=self.conversation_id
        ).update(
            updated_at=models.functions.Now()
        )
