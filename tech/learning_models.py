
from django.conf import settings
from django.db import models


class TechCodeExample(models.Model):
    LANGUAGE_CHOICES = [
        ("html", "HTML"),
        ("css", "CSS"),
        ("javascript", "JavaScript"),
        ("python", "Python"),
        ("sql", "SQL"),
        ("json", "JSON"),
        ("bash", "Bash"),
        ("other", "Other"),
    ]

    lesson = models.ForeignKey(
        "tech.TechLesson",
        on_delete=models.CASCADE,
        related_name="code_examples",
    )
    title = models.CharField(max_length=200)
    language = models.CharField(
        max_length=20,
        choices=LANGUAGE_CHOICES,
        default="javascript",
    )
    description = models.TextField(blank=True)
    code = models.TextField()
    explanation = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.lesson.title} - {self.title}"


class TechPracticeExercise(models.Model):
    LANGUAGE_CHOICES = TechCodeExample.LANGUAGE_CHOICES

    lesson = models.ForeignKey(
        "tech.TechLesson",
        on_delete=models.CASCADE,
        related_name="practice_exercises",
    )
    title = models.CharField(max_length=200)
    instructions = models.TextField()
    language = models.CharField(
        max_length=20,
        choices=LANGUAGE_CHOICES,
        default="javascript",
    )
    starter_code = models.TextField(blank=True)
    expected_output = models.TextField(blank=True)
    hint = models.TextField(blank=True)
    solution_code = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.lesson.title} - {self.title}"


class TechStudentProject(models.Model):
    LANGUAGE_CHOICES = TechCodeExample.LANGUAGE_CHOICES

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tech_projects",
    )
    lesson = models.ForeignKey(
        "tech.TechLesson",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_projects",
    )
    title = models.CharField(max_length=200)
    language = models.CharField(
        max_length=20,
        choices=LANGUAGE_CHOICES,
        default="javascript",
    )
    code = models.TextField(blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.title} - {self.student}"
