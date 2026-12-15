
import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("ai_services", "0002_alter_aicalllog_feature"),
    ]

    operations = [
        migrations.AlterField(
            model_name="aicalllog",
            name="feature",
            field=models.CharField(
                max_length=32,
                choices=[
                    ("lesson", "Lesson Generator"),
                    ("quiz", "Quiz Generator"),
                    ("flashcards", "Flashcards"),
                    ("summary", "Summary"),
                    ("exam_questions", "Exam Questions"),
                    ("exam_resource", "Exam Resource Generator"),
                    ("ai_tutor", "AI Tutor"),
                ],
                db_index=True,
            ),
        ),

        migrations.CreateModel(
            name="TutorConversation",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                (
                    "title",
                    models.CharField(
                        max_length=160,
                        default="New conversation",
                    ),
                ),
                (
                    "context",
                    models.CharField(
                        max_length=30,
                        choices=[
                            ("general", "General Learning"),
                            ("tech", "Technology Academy"),
                            ("exam_prep", "Exam Preparation"),
                            ("school", "School Learning"),
                        ],
                        default="general",
                        db_index=True,
                    ),
                ),
                (
                    "context_label",
                    models.CharField(
                        max_length=120,
                        blank=True,
                        help_text="Optional course, topic, class or learning module name.",
                    ),
                ),
                (
                    "subject",
                    models.CharField(max_length=120, blank=True),
                ),
                (
                    "class_level",
                    models.CharField(max_length=80, blank=True),
                ),
                (
                    "is_archived",
                    models.BooleanField(default=False),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True),
                ),
                (
                    "updated_at",
                    models.DateTimeField(auto_now=True, db_index=True),
                ),
                (
                    "user",
                    models.ForeignKey(
                        to=settings.AUTH_USER_MODEL,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="tutor_conversations",
                    ),
                ),
            ],
            options={
                "ordering": ["-updated_at"],
                "indexes": [
                    models.Index(
                        fields=["user", "is_archived", "-updated_at"],
                        name="tutor_user_archive_idx",
                    ),
                    models.Index(
                        fields=["user", "context", "-updated_at"],
                        name="tutor_user_context_idx",
                    ),
                ],
            },
        ),

        migrations.CreateModel(
            name="TutorMessage",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                (
                    "role",
                    models.CharField(
                        max_length=12,
                        choices=[
                            ("user", "Student"),
                            ("assistant", "AI Tutor"),
                        ],
                        db_index=True,
                    ),
                ),
                (
                    "content",
                    models.TextField(),
                ),
                (
                    "metadata",
                    models.JSONField(default=dict, blank=True),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True, db_index=True),
                ),
                (
                    "conversation",
                    models.ForeignKey(
                        to="ai_services.tutorconversation",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="messages",
                    ),
                ),
            ],
            options={
                "ordering": ["created_at"],
                "indexes": [
                    models.Index(
                        fields=["conversation", "created_at"],
                        name="tutor_msg_conv_time_idx",
                    ),
                ],
            },
        ),
    ]
