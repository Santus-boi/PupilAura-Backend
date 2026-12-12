
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


# =========================================================
# EXAMINATION
# =========================================================

class Exam(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=None,
    )

    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class ExamSubject(models.Model):
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name="subjects",
    )

    name = models.CharField(max_length=150)
    code = models.CharField(max_length=50, blank=True)
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=None,
    )

    class Meta:
        ordering = ["order", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["exam", "name"],
                name="unique_exam_subject",
            )
        ]

    def __str__(self):
        return f"{self.exam.name} - {self.name}"


class ExamYear(models.Model):
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name="years",
    )

    year = models.PositiveIntegerField()
    published = models.BooleanField(default=True)
    is_archived = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    # Some examinations require students to select subjects.
    subject_selection_required = models.BooleanField(default=False)

    minimum_subjects = models.PositiveIntegerField(default=0)

    maximum_subjects = models.PositiveIntegerField(
        null=True,
        blank=True,
        default=None,
    )

    class Meta:
        ordering = ["-year"]
        constraints = [
            models.UniqueConstraint(
                fields=["exam", "year"],
                name="unique_exam_year",
            )
        ]

    def clean(self):
        errors = {}

        if (
            self.maximum_subjects is not None
            and self.maximum_subjects < self.minimum_subjects
        ):
            errors["maximum_subjects"] = (
                "Maximum subjects cannot be less than minimum subjects."
            )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.exam.name} - {self.year}"


# =========================================================
# YEAR-SPECIFIC SUBJECTS
# =========================================================

class ExamYearSubject(models.Model):
    year = models.ForeignKey(
        ExamYear,
        on_delete=models.PROTECT,
        related_name="year_subjects",
    )

    subject = models.ForeignKey(
        ExamSubject,
        on_delete=models.PROTECT,
        related_name="year_subjects",
    )

    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    is_compulsory = models.BooleanField(default=False)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=None,
    )

    class Meta:
        ordering = ["order", "subject__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["year", "subject"],
                name="unique_year_subject",
            )
        ]

    def clean(self):
        if (
            self.year_id
            and self.subject_id
            and self.year.exam_id != self.subject.exam_id
        ):
            raise ValidationError({
                "subject": (
                    "This subject does not belong to the "
                    "examination selected for this year."
                )
            })

    def __str__(self):
        return f"{self.year} - {self.subject.name}"


# =========================================================
# SYLLABUS
# =========================================================

class ExamSyllabus(models.Model):
    year_subject = models.OneToOneField(
        ExamYearSubject,
        on_delete=models.PROTECT,
        related_name="syllabus",
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    version = models.CharField(max_length=50, default="1.0")
    published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["year_subject__subject__name"]

    def __str__(self):
        return f"{self.title} - {self.year_subject}"


class SyllabusTopic(models.Model):
    syllabus = models.ForeignKey(
        ExamSyllabus,
        on_delete=models.PROTECT,
        related_name="topics",
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    learning_objectives = models.TextField(blank=True)

    order = models.PositiveIntegerField(default=0)
    published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return f"{self.syllabus.title} - {self.title}"


# =========================================================
# STRUCTURED LESSONS
# =========================================================

class TopicLesson(models.Model):
    topic = models.ForeignKey(
        SyllabusTopic,
        on_delete=models.PROTECT,
        related_name="lessons",
    )

    title = models.CharField(max_length=255)

    introduction = models.TextField(blank=True)
    content = models.TextField(blank=True)

    main_image = models.ImageField(
        upload_to="exam_lessons/main/",
        blank=True,
        null=True,
    )
    # Flexible lesson sections:
    # objectives, explanations, definitions, examples,
    # diagrams, activities, summaries and further reading.
    structured_content = models.JSONField(
        default=dict,
        blank=True,
    )

    video_url = models.URLField(blank=True)

    file = models.FileField(
        upload_to="exam_lessons/",
        blank=True,
        null=True,
    )

    duration_minutes = models.PositiveIntegerField(default=0)

    order = models.PositiveIntegerField(default=0)
    published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return f"{self.topic.title} - {self.title}"

    
    def clean(self):
        super().clean()

        if self.published and not self.main_image:
            was_already_published = (
                self.pk
                and TopicLesson.objects.filter(
                    pk=self.pk,
                    published=True,
                ).exists()
            )

            if not was_already_published:
                raise ValidationError({
                    "main_image": (
                        "Upload a main lesson image before publishing."
                    )
                })


class LessonSection(models.Model):
    SECTION_TYPES = [
        ("definition", "Definition"),
        ("explanation", "Explanation"),
        ("characteristics", "Characteristics"),
        ("types", "Types / Classification"),
        ("examples", "Examples"),
        ("similarities", "Similarities"),
        ("differences", "Differences"),
        ("functions", "Functions"),
        ("importance", "Importance"),
        ("process", "Processes / Stages"),
        ("applications", "Applications"),
        ("advantages", "Advantages"),
        ("disadvantages", "Disadvantages"),
        ("summary", "Summary"),
        ("key_points", "Key Points"),
        ("custom", "Custom Section"),
    ]

    lesson = models.ForeignKey(
        TopicLesson,
        on_delete=models.CASCADE,
        related_name="sections",
    )

    section_type = models.CharField(
        max_length=30,
        choices=SECTION_TYPES,
    )

    title = models.CharField(max_length=255, blank=True)
    content = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.lesson.title} - {self.get_section_type_display()}"


class LessonTableColumn(models.Model):
    section = models.ForeignKey(
        LessonSection,
        on_delete=models.CASCADE,
        related_name="columns",
    )

    heading = models.CharField(max_length=150)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.heading


class LessonTableRow(models.Model):
    section = models.ForeignKey(
        LessonSection,
        on_delete=models.CASCADE,
        related_name="rows",
    )

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.section} - Row {self.order}"


class LessonTableCell(models.Model):
    row = models.ForeignKey(
        LessonTableRow,
        on_delete=models.CASCADE,
        related_name="cells",
    )

    column = models.ForeignKey(
        LessonTableColumn,
        on_delete=models.CASCADE,
        related_name="cells",
    )

    content = models.TextField(blank=True)

    def clean(self):
        super().clean()

        if (
            self.row_id
            and self.column_id
            and self.row.section_id != self.column.section_id
        ):
            raise ValidationError({
                "column": (
                    "This column does not belong to "
                    "the selected table section."
                )
            })

    def __str__(self):
        return f"{self.column.heading}: {self.content[:40]}"


class LessonImage(models.Model):
    lesson = models.ForeignKey(
        TopicLesson,
        on_delete=models.CASCADE,
        related_name="images",
    )

    section = models.ForeignKey(
        LessonSection,
        on_delete=models.CASCADE,
        related_name="images",
        null=True,
        blank=True,
    )

    image = models.ImageField(
        upload_to="exam_lessons/illustrations/",
    )

    caption = models.CharField(max_length=255, blank=True)
    alt_text = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
    def clean(self):
        super().clean()

        if (
            self.section_id
            and self.lesson_id
            and self.section.lesson_id != self.lesson_id
        ):
            raise ValidationError({
                "section": "This section belongs to another lesson."
            })

    def __str__(self):
        return f"Image for {self.lesson.title}"


# =========================================================
# EXAMINATION RESOURCES
# =========================================================


class ExamResource(models.Model):

    RESOURCE_TYPES = [
        ("past_questions", "Past Questions"),
        ("solutions", "Solutions / Answers"),
        ("lesson", "Exam Lesson"),
        ("topic_exercise", "Topic Exercise"),
        ("practical", "Practical"),
        ("mock_exam", "Mock Exam"),
        ("revision", "Revision Materials"),
    ]

    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name="resources",
    )

    subject = models.ForeignKey(
        ExamSubject,
        on_delete=models.CASCADE,
        related_name="resources",
    )

    # Only Past Questions require an examination year.
    year = models.ForeignKey(
        ExamYear,
        on_delete=models.CASCADE,
        related_name="resources",
        null=True,
        blank=True,
    )

    year_subject = models.ForeignKey(
        ExamYearSubject,
        on_delete=models.PROTECT,
        related_name="resources",
        null=True,
        blank=True,
    )

    topic = models.ForeignKey(
        SyllabusTopic,
        on_delete=models.PROTECT,
        related_name="resources",
        null=True,
        blank=True,
    )

    resource_type = models.CharField(
        max_length=30,
        choices=RESOURCE_TYPES,
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        default=None,
    )

    content = models.TextField(blank=True)

    structured_content = models.JSONField(
        default=dict,
        blank=True,
    )

    file = models.FileField(
        upload_to="exam_resources/",
        blank=True,
        null=True,
    )

    video_url = models.URLField(blank=True)

    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]

        def clean(self):
        errors = {}

        if self.subject_id and self.exam_id:
            if self.subject.exam_id != self.exam_id:
                errors["subject"] = (
                    "The selected subject does not belong "
                    "to the selected examination."
                )

        # Only Past Questions may have an examination year.
        if self.resource_type == "past_questions" and not self.year_id:
            errors["year"] = (
                "An examination year is required for Past Questions."
            )

        if self.resource_type != "past_questions" and self.year_id:
            errors["year"] = (
                "Only Past Questions can have an examination year."
            )

        if self.year_id and self.exam_id:
            if self.year.exam_id != self.exam_id:
                errors["year"] = (
                    "The selected year does not belong "
                    "to the selected examination."
                )

        if self.year_subject_id:
            year_subject = self.year_subject

            if self.year_id and year_subject.year_id != self.year_id:
                errors["year_subject"] = (
                    "The selected year subject belongs to another year."
                )

            if (
                self.subject_id
                and year_subject.subject_id != self.subject_id
            ):
                errors["year_subject"] = (
                    "The selected year subject does not match "
                    "the selected subject."
                )

            if (
                self.exam_id
                and year_subject.year.exam_id != self.exam_id
            ):
                errors["year_subject"] = (
                    "The selected year subject belongs to another exam."
                )

        if self.topic_id:
            topic_year_subject = self.topic.syllabus.year_subject

            if (
                self.year_id
                and topic_year_subject.year_id != self.year_id
            ):
                errors["topic"] = (
                    "The selected topic belongs to another examination year."
                )

            if (
                self.subject_id
                and topic_year_subject.subject_id != self.subject_id
            ):
                errors["topic"] = (
                    "The selected topic belongs to another subject."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        year_label = (
            str(self.year.year)
            if self.year_id
            else "No Year"
        )

        return (
            f"{self.exam.name} - "
            f"{self.subject.name} - "
            f"{year_label} - "
            f"{self.title}"
        )

# =========================================================
# CBT TEST SETTINGS
# =========================================================

class ExamTestSettings(models.Model):
    resource = models.OneToOneField(
        ExamResource,
        on_delete=models.CASCADE,
        related_name="test_settings",
    )

    duration_minutes = models.PositiveIntegerField(default=60)

    # Zero means use all available questions.
    question_limit = models.PositiveIntegerField(default=0)

    pass_mark = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=50,
    )

    randomize_questions = models.BooleanField(default=False)
    randomize_choices = models.BooleanField(default=False)

    allow_review = models.BooleanField(default=True)

    negative_marking = models.BooleanField(default=False)

    negative_mark_value = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    show_answers_after_submit = models.BooleanField(default=True)

    def clean(self):
        errors = {}

        if self.pass_mark > 100:
            errors["pass_mark"] = "Pass mark cannot exceed 100."

        if self.negative_mark_value < 0:
            errors["negative_mark_value"] = (
                "Negative mark value cannot be less than zero."
            )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"Test settings - {self.resource.title}"


# =========================================================
# QUESTIONS
# =========================================================

class ExamQuestion(models.Model):

    QUESTION_TYPES = [
        ("mcq", "Multiple Choice"),
        ("theory", "Theory"),
        ("practical", "Practical"),
    ]

    DIFFICULTY_LEVELS = [
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    ]

    resource = models.ForeignKey(
        ExamResource,
        on_delete=models.CASCADE,
        related_name="questions",
    )

    source_question = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="solution_copies",
    )

    topic = models.ForeignKey(
        SyllabusTopic,
        on_delete=models.PROTECT,
        related_name="questions",
        null=True,
        blank=True,
    )

    question_number = models.PositiveIntegerField()

    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPES,
        default="mcq",
    )

    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_LEVELS,
        default="medium",
    )

    question_text = models.TextField()
    explanation = models.TextField(blank=True)
    correct_answer = models.TextField(blank=True)
    solution = models.TextField(blank=True)

    marks = models.PositiveIntegerField(default=1)

    image = models.ImageField(
        upload_to="exam_questions/",
        blank=True,
        null=True,
    )

    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "question_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["resource", "question_number"],
                name="unique_resource_question_number",
            )
        ]

  
    def clean(self):
        errors = {}

        if self.source_question_id and self.resource_id:
            source = self.source_question
            resource = self.resource
            source_resource = source.resource

            if source.pk == self.pk:
                errors["source_question"] = (
                    "A question cannot reference itself."
                )

            if resource.resource_type != "solutions":
                errors["source_question"] = (
                    "Source questions can only be linked "
                    "from a Solutions resource."
                )

            if source_resource.resource_type != "past_questions":
                errors["source_question"] = (
                    "The selected source must belong "
                    "to a Past Questions resource."
                )

            if source_resource.exam_id != resource.exam_id:
                errors["source_question"] = (
                    "The source question must belong "
                    "to the same examination."
                )

            if source_resource.subject_id != resource.subject_id:
                errors["source_question"] = (
                    "The source question must belong "
                    "to the same subject."
                )

            if (
                resource.year_id
                and source_resource.year_id != resource.year_id
            ):
                errors["source_question"] = (
                    "The source question must belong "
                    "to the same examination year."
                )

        if self.topic_id and self.resource_id:
            topic_year_subject = self.topic.syllabus.year_subject
            resource = self.resource

            if (
                topic_year_subject.subject_id
                != resource.subject_id
            ):
                errors["topic"] = (
                    "The question topic must belong "
                    "to the same subject as its resource."
                )

            if (
                resource.year_id
                and topic_year_subject.year_id != resource.year_id
            ):
                errors["topic"] = (
                    "The question topic must belong "
                    "to the same examination year as its resource."
                )

            if (
                resource.year_subject_id
                and topic_year_subject.pk != resource.year_subject_id
            ):
                errors["topic"] = (
                    "The question topic must belong "
                    "to the resource's selected syllabus."
                )

        if errors:
            raise ValidationError(errors)



# =========================================================
# QUESTION CHOICES
# =========================================================

class ExamChoice(models.Model):
    question = models.ForeignKey(
        ExamQuestion,
        on_delete=models.CASCADE,
        related_name="choices",
    )

    text = models.TextField()
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["question", "order"],
                name="unique_question_choice_order",
            )
        ]

    def __str__(self):
        return self.text[:80]


# =========================================================
# STUDENT EXAMINATION REGISTRATION
# =========================================================

class ExamRegistration(models.Model):

    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="exam_registrations",
    )

    year = models.ForeignKey(
        ExamYear,
        on_delete=models.PROTECT,
        related_name="registrations",
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active",
    )

    class Meta:
        ordering = ["-registered_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "year"],
                name="unique_student_exam_registration",
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.year}"


class ExamRegistrationSubject(models.Model):
    registration = models.ForeignKey(
        ExamRegistration,
        on_delete=models.CASCADE,
        related_name="selected_subjects",
    )

    year_subject = models.ForeignKey(
        ExamYearSubject,
        on_delete=models.PROTECT,
        related_name="registrations",
    )

    selected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["registration", "year_subject"],
                name="unique_registration_year_subject",
            )
        ]

    def clean(self):
        if (
            self.registration_id
            and self.year_subject_id
            and self.registration.year_id != self.year_subject.year_id
        ):
            raise ValidationError({
                "year_subject": (
                    "The selected subject does not belong "
                    "to the registered examination year."
                )
            })

    def __str__(self):
        return (
            f"{self.registration.student} - "
            f"{self.year_subject.subject.name}"
        )


# =========================================================
# STUDENT EXAMINATION ATTEMPTS
# =========================================================

class ExamAttempt(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="exam_attempts",
    )

    resource = models.ForeignKey(
        ExamResource,
        on_delete=models.PROTECT,
        related_name="attempts",
    )

    started_at = models.DateTimeField(auto_now_add=True)

    submitted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    score = models.PositiveIntegerField(default=0)
    total_marks = models.PositiveIntegerField(default=0)

    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    passed = models.BooleanField(default=False)
    completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return (
            f"{self.student} - "
            f"{self.resource.title} - "
            f"{self.percentage}%"
        )


class ExamAnswer(models.Model):
    attempt = models.ForeignKey(
        ExamAttempt,
        on_delete=models.CASCADE,
        related_name="answers",
    )

    question = models.ForeignKey(
        ExamQuestion,
        on_delete=models.PROTECT,
        related_name="exam_answers",
    )

    selected_choice = models.ForeignKey(
        ExamChoice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="selected_exam_answers",
    )

    is_correct = models.BooleanField(default=False)
    marks_awarded = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="unique_attempt_question",
            )
        ]

    def __str__(self):
        return (
            f"{self.attempt} - "
            f"Question {self.question.question_number}"
        )


# =========================================================
# STUDENT LESSON PROGRESS
# =========================================================

class LessonProgress(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="exam_lesson_progress",
    )

    lesson = models.ForeignKey(
        TopicLesson,
        on_delete=models.PROTECT,
        related_name="student_progress",
    )

    completed = models.BooleanField(default=False)

    started_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    last_accessed = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "lesson"],
                name="unique_student_exam_lesson_progress",
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.lesson.title}"


# =========================================================
# STUDENT TOPIC PROGRESS
# =========================================================

class TopicProgress(models.Model):

    STATUS_CHOICES = [
        ("not_started", "Not Started"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="exam_topic_progress",
    )

    topic = models.ForeignKey(
        SyllabusTopic,
        on_delete=models.PROTECT,
        related_name="student_progress",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="not_started",
    )

    started_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    last_accessed = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "topic"],
                name="unique_student_exam_topic_progress",
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.topic.title}"
