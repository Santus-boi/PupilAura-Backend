
from django.conf import settings
from django.db import models
from django.db.models import Q


class NurseryLesson(models.Model):
    school_class = models.ForeignKey(
        "learning.SchoolClass",
        on_delete=models.CASCADE,
        related_name="nursery_lessons",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    learning_objective = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    content = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="nursery/lessons/images/",
        blank=True,
        null=True,
    )
    audio = models.FileField(
        upload_to="nursery/lessons/audio/",
        blank=True,
        null=True,
    )
    order = models.PositiveIntegerField(default=0)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return f"{self.school_class.name} - {self.title}"


class NurseryStory(models.Model):
    school_classes = models.ManyToManyField(
        "learning.SchoolClass",
        related_name="nursery_stories",
        blank=True,
    )
    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True)
    content = models.TextField()
    cover_image = models.ImageField(
        upload_to="nursery/stories/covers/",
        blank=True,
        null=True,
    )
    audio = models.FileField(
        upload_to="nursery/stories/audio/",
        blank=True,
        null=True,
    )
    order = models.PositiveIntegerField(default=0)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class NurseryGame(models.Model):
    class Category(models.TextChoices):
        ALPHABET = "alphabet", "Alphabet"
        NUMBERS = "numbers", "Numbers"
        COLORS = "colors", "Colors"
        SHAPES = "shapes", "Shapes"
        MEMORY = "memory", "Memory"
        PUZZLES = "puzzles", "Puzzles"
        GENERAL = "general", "General Learning"

    school_classes = models.ManyToManyField(
        "learning.SchoolClass",
        related_name="nursery_games",
        blank=True,
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.GENERAL,
    )
    game_key = models.SlugField(max_length=100, unique=True)
    instructions = models.TextField(blank=True)
    min_age = models.PositiveSmallIntegerField(default=2)
    max_age = models.PositiveSmallIntegerField(default=6)
    thumbnail = models.ImageField(
        upload_to="nursery/games/",
        blank=True,
        null=True,
    )
    order = models.PositiveIntegerField(default=0)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]
        constraints = [
            models.CheckConstraint(
                condition=Q(min_age__lte=models.F("max_age")),
                name="nursery_game_valid_age_range",
            ),
        ]

    def __str__(self):
        return self.title


class NurseryProgress(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="nursery_progress",
    )
    lesson = models.ForeignKey(
        NurseryLesson,
        on_delete=models.CASCADE,
        related_name="progress_records",
        null=True,
        blank=True,
    )
    story = models.ForeignKey(
        NurseryStory,
        on_delete=models.CASCADE,
        related_name="progress_records",
        null=True,
        blank=True,
    )
    game = models.ForeignKey(
        NurseryGame,
        on_delete=models.CASCADE,
        related_name="progress_records",
        null=True,
        blank=True,
    )
    completed = models.BooleanField(default=False)
    score = models.PositiveIntegerField(null=True, blank=True)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(
                        lesson__isnull=False,
                        story__isnull=True,
                        game__isnull=True,
                    )
                    | Q(
                        lesson__isnull=True,
                        story__isnull=False,
                        game__isnull=True,
                    )
                    | Q(
                        lesson__isnull=True,
                        story__isnull=True,
                        game__isnull=False,
                    )
                ),
                name="nursery_progress_one_target",
            ),
            models.UniqueConstraint(
                fields=["user", "lesson"],
                condition=Q(lesson__isnull=False),
                name="unique_nursery_lesson_progress",
            ),
            models.UniqueConstraint(
                fields=["user", "story"],
                condition=Q(story__isnull=False),
                name="unique_nursery_story_progress",
            ),
            models.UniqueConstraint(
                fields=["user", "game"],
                condition=Q(game__isnull=False),
                name="unique_nursery_game_progress",
            ),
        ]

    def __str__(self):
        return f"{self.user} - Nursery progress"
