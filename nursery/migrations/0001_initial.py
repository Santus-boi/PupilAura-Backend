# Generated for PupilAura Nursery

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("learning", "0014_curriculummaterial"),
    ]

    operations = [
        migrations.CreateModel(
            name="NurseryLesson",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("title", models.CharField(max_length=200)),
                ("description", models.TextField(blank=True)),
                ("learning_objective", models.TextField(blank=True)),
                ("instructions", models.TextField(blank=True)),
                ("content", models.TextField(blank=True)),
                (
                    "image",
                    models.ImageField(
                        blank=True,
                        null=True,
                        upload_to="nursery/lessons/images/",
                    ),
                ),
                (
                    "audio",
                    models.FileField(
                        blank=True,
                        null=True,
                        upload_to="nursery/lessons/audio/",
                    ),
                ),
                ("order", models.PositiveIntegerField(default=0)),
                ("published", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "school_class",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="nursery_lessons",
                        to="learning.schoolclass",
                    ),
                ),
            ],
            options={
                "ordering": ["order", "title"],
            },
        ),

        migrations.CreateModel(
            name="NurseryStory",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("title", models.CharField(max_length=200)),
                ("summary", models.TextField(blank=True)),
                ("content", models.TextField()),
                (
                    "cover_image",
                    models.ImageField(
                        blank=True,
                        null=True,
                        upload_to="nursery/stories/covers/",
                    ),
                ),
                (
                    "audio",
                    models.FileField(
                        blank=True,
                        null=True,
                        upload_to="nursery/stories/audio/",
                    ),
                ),
                ("order", models.PositiveIntegerField(default=0)),
                ("published", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "school_classes",
                    models.ManyToManyField(
                        blank=True,
                        related_name="nursery_stories",
                        to="learning.schoolclass",
                    ),
                ),
            ],
            options={
                "ordering": ["order", "title"],
            },
        ),

        migrations.CreateModel(
            name="NurseryGame",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("title", models.CharField(max_length=200)),
                ("description", models.TextField(blank=True)),
                (
                    "category",
                    models.CharField(
                        choices=[
                            ("alphabet", "Alphabet"),
                            ("numbers", "Numbers"),
                            ("colors", "Colors"),
                            ("shapes", "Shapes"),
                            ("memory", "Memory"),
                            ("puzzles", "Puzzles"),
                            ("general", "General Learning"),
                        ],
                        default="general",
                        max_length=20,
                    ),
                ),
                ("game_key", models.SlugField(max_length=100, unique=True)),
                ("instructions", models.TextField(blank=True)),
                ("min_age", models.PositiveSmallIntegerField(default=2)),
                ("max_age", models.PositiveSmallIntegerField(default=6)),
                (
                    "thumbnail",
                    models.ImageField(
                        blank=True,
                        null=True,
                        upload_to="nursery/games/",
                    ),
                ),
                ("order", models.PositiveIntegerField(default=0)),
                ("published", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "school_classes",
                    models.ManyToManyField(
                        blank=True,
                        related_name="nursery_games",
                        to="learning.schoolclass",
                    ),
                ),
            ],
            options={
                "ordering": ["order", "title"],
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(
                            min_age__lte=models.F("max_age")
                        ),
                        name="nursery_game_valid_age_range",
                    ),
                ],
            },
        ),

        migrations.CreateModel(
            name="NurseryProgress",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("completed", models.BooleanField(default=False)),
                ("score", models.PositiveIntegerField(blank=True, null=True)),
                (
                    "time_spent_seconds",
                    models.PositiveIntegerField(default=0),
                ),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "game",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="progress_records",
                        to="nursery.nurserygame",
                    ),
                ),
                (
                    "lesson",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="progress_records",
                        to="nursery.nurserylesson",
                    ),
                ),
                (
                    "story",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="progress_records",
                        to="nursery.nurserystory",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="nursery_progress",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-updated_at"],
                "constraints": [
                    models.CheckConstraint(
                        condition=(
                            models.Q(
                                lesson__isnull=False,
                                story__isnull=True,
                                game__isnull=True,
                            )
                            | models.Q(
                                lesson__isnull=True,
                                story__isnull=False,
                                game__isnull=True,
                            )
                            | models.Q(
                                lesson__isnull=True,
                                story__isnull=True,
                                game__isnull=False,
                            )
                        ),
                        name="nursery_progress_one_target",
                    ),
                    models.UniqueConstraint(
                        fields=("user", "lesson"),
                        condition=models.Q(lesson__isnull=False),
                        name="unique_nursery_lesson_progress",
                    ),
                    models.UniqueConstraint(
                        fields=("user", "story"),
                        condition=models.Q(story__isnull=False),
                        name="unique_nursery_story_progress",
                    ),
                    models.UniqueConstraint(
                        fields=("user", "game"),
                        condition=models.Q(game__isnull=False),
                        name="unique_nursery_game_progress",
                    ),
                ],
            },
        ),
    ]