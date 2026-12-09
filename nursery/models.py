
from django.conf import settings
from django.db import models
from django.db.models import Q


# ============================================================
# NURSERY CLASS STRUCTURE
# ============================================================

class NurseryClass(models.Model):

    class ClassType(models.TextChoices):
        PLAYGROUP = "playgroup", "Playgroup"
        NURSERY_1 = "nursery_1", "Nursery 1"
        NURSERY_2 = "nursery_2", "Nursery 2"
        NURSERY_3 = "nursery_3", "Nursery 3"

    name = models.CharField(max_length=100, unique=True)

    class_type = models.CharField(
        max_length=20,
        choices=ClassType.choices,
        unique=True,
    )

    description = models.TextField(blank=True)

    min_age = models.PositiveSmallIntegerField(default=2)
    max_age = models.PositiveSmallIntegerField(default=6)

    # Class enrollment fee.
    # Zero means the class is free.
    # Positive values require payment before access.
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=(
            "Enrollment fee in Nigerian Naira. "
            "Use 0 for free enrollment."
        ),
    )

    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]

        constraints = [
            models.CheckConstraint(
                condition=Q(min_age__lte=models.F("max_age")),
                name="nursery_class_valid_age_range",
            ),
            models.CheckConstraint(
                condition=Q(price__gte=0),
                name="nursery_class_price_nonnegative",
            ),
        ]

    def __str__(self):
        return self.name

    @property
    def is_free(self):
        return self.price <= 0


# ============================================================
# LEGACY NURSERY ENROLLMENT
# ============================================================

class NurseryEnrollment(models.Model):
    """
    Legacy enrollment model.

    Retained for compatibility with existing records.
    New Nursery enrollments must use ProgrammeEnrollment.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="nursery_enrollment",
    )

    nursery_class = models.ForeignKey(
        NurseryClass,
        on_delete=models.PROTECT,
        related_name="enrollments",
    )

    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-enrolled_at"]

    def __str__(self):
        return f"{self.user} - {self.nursery_class}"


# ============================================================
# NURSERY CURRICULUM
# ============================================================

class NurserySubject(models.Model):

    nursery_class = models.ForeignKey(
        NurseryClass,
        on_delete=models.CASCADE,
        related_name="subjects",
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]

        constraints = [
            models.UniqueConstraint(
                fields=["nursery_class", "name"],
                name="unique_nursery_subject_per_class",
            ),
        ]

    def __str__(self):
        return f"{self.nursery_class.name} - {self.name}"


class NurseryTerm(models.Model):

    class TermType(models.TextChoices):
        FIRST = "first", "First Term"
        SECOND = "second", "Second Term"
        THIRD = "third", "Third Term"

    nursery_subject = models.ForeignKey(
        NurserySubject,
        on_delete=models.CASCADE,
        related_name="terms",
    )

    name = models.CharField(max_length=100)

    term_type = models.CharField(
        max_length=20,
        choices=TermType.choices,
    )

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

        constraints = [
            models.UniqueConstraint(
                fields=["nursery_subject", "term_type"],
                name="unique_nursery_term_per_subject",
            ),
        ]

    def __str__(self):
        return (
            f"{self.nursery_subject.nursery_class.name} - "
            f"{self.nursery_subject.name} - {self.name}"
        )


class NurseryWeek(models.Model):

    nursery_term = models.ForeignKey(
        NurseryTerm,
        on_delete=models.CASCADE,
        related_name="weeks",
    )

    number = models.PositiveIntegerField()
    title = models.CharField(max_length=200, blank=True)
    overview = models.TextField(blank=True)
    activities = models.TextField(blank=True)

    class Meta:
        ordering = ["number"]

        constraints = [
            models.UniqueConstraint(
                fields=["nursery_term", "number"],
                name="unique_nursery_week_per_term",
            ),
        ]

    def __str__(self):
        return f"Week {self.number} - {self.nursery_term}"


class NurseryCurriculumLesson(models.Model):

    nursery_week = models.ForeignKey(
        NurseryWeek,
        on_delete=models.CASCADE,
        related_name="lessons",
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    objectives = models.TextField(blank=True)
    content = models.TextField(blank=True)
    examples = models.TextField(blank=True)
    key_points = models.TextField(blank=True)
    activity = models.TextField(blank=True)
    practical = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="nursery/curriculum/images/",
        blank=True,
        null=True,
    )

    audio = models.FileField(
        upload_to="nursery/curriculum/audio/",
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


# ============================================================
# NURSERY STORIES
# ============================================================

class NurseryStory(models.Model):

    nursery_classes = models.ManyToManyField(
        NurseryClass,
        related_name="stories",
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


# ============================================================
# NURSERY GAMES
# ============================================================

class NurseryGame(models.Model):

    class Category(models.TextChoices):
        ALPHABET = "alphabet", "Alphabet"
        NUMBERS = "numbers", "Numbers"
        COLORS = "colors", "Colors"
        SHAPES = "shapes", "Shapes"
        MEMORY = "memory", "Memory"
        PUZZLES = "puzzles", "Puzzles"
        GENERAL = "general", "General Learning"

    nursery_classes = models.ManyToManyField(
        NurseryClass,
        related_name="games",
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

# ===========================================
# NURSERY PROGRESS
# ============================================================

class NurseryProgress(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="nursery_progress",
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
                        story__isnull=False,
                        game__isnull=True,
                    )
                    | Q(
                        story__isnull=True,
                        game__isnull=False,
                    )
                ),
                name="nursery_progress_one_target",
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
