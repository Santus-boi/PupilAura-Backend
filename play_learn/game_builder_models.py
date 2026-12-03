
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q, F

from .models import PlayGame


# ==========================================================
# GAME BUILDER - SUPPORTED GAME FORMATS
# ==========================================================

class GameContent(models.Model):

    class GameFormat(models.TextChoices):
        MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
        TRUE_FALSE = "true_false", "True or False"
        SHORT_ANSWER = "short_answer", "Short Answer"
        FILL_BLANKS = "fill_blanks", "Fill in the Blanks"
        SPELLING = "spelling", "Spelling Challenge"
        WORD_MATCHING = "word_matching", "Word Matching"
        VOCABULARY = "vocabulary", "Vocabulary"
        SENTENCE_BUILDING = "sentence_building", "Sentence Building"
        ARITHMETIC = "arithmetic", "Arithmetic Challenge"
        NUMBER_SEQUENCE = "number_sequence", "Number Sequences"
        MEMORY_MATCH = "memory_match", "Memory Matching"
        PICTURE_MATCHING = "picture_matching", "Picture Matching"
        PUZZLE = "puzzle", "Puzzle"
        DRAG_DROP = "drag_drop", "Drag and Drop"
        SORTING = "sorting", "Sorting"
        LABELING = "labeling", "Image Labeling"
        CLASSIFICATION = "classification", "Classification"
        DIAGRAM_LABELING = "diagram_labeling", "Science Diagram Labeling"
        STORY_CHALLENGE = "story_challenge", "Story-Based Challenge"
        SEQUENCE_ORDERING = "sequence_ordering", "Sequence Ordering"
        CUSTOM = "custom", "Custom Interactive Game"

    game = models.OneToOneField(
        PlayGame,
        on_delete=models.CASCADE,
        related_name="game_content",
    )

    game_format = models.CharField(
        max_length=40,
        choices=GameFormat.choices,
        default=GameFormat.MULTIPLE_CHOICE,
    )

    instructions = models.TextField(
        blank=True,
        help_text="Instructions displayed to students before gameplay.",
    )

    introduction = models.TextField(
        blank=True,
        help_text="Optional introduction displayed before the game begins.",
    )

    completion_message = models.TextField(
        blank=True,
        help_text="Message displayed when the student completes the game.",
    )

    time_limit_seconds = models.PositiveIntegerField(
        default=0,
        help_text="Set to 0 for no overall time limit.",
    )

    max_attempts = models.PositiveIntegerField(
        default=0,
        help_text="Set to 0 to allow unlimited attempts.",
    )

    pass_percentage = models.PositiveSmallIntegerField(
        default=50,
        help_text="Minimum percentage required to pass.",
    )

    shuffle_questions = models.BooleanField(default=False)

    shuffle_answers = models.BooleanField(default=False)

    show_feedback = models.BooleanField(default=True)

    show_explanations = models.BooleanField(default=True)

    allow_retry = models.BooleanField(default=True)

    show_correct_answers = models.BooleanField(default=True)

    settings = models.JSONField(
        default=dict,
        blank=True,
        help_text=(
            "Additional game-format configuration. "
            "This must contain a JSON object."
        ),
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["game__order", "game__name"]

        verbose_name = "Game Content"
        verbose_name_plural = "Game Contents"

        constraints = [
            models.CheckConstraint(
                condition=Q(pass_percentage__lte=100),
                name="gamecontent_pass_percentage_lte_100",
            ),
        ]

    def __str__(self):
        return f"{self.game.name} - {self.get_game_format_display()}"

    def clean(self):
        super().clean()

        errors = {}

        if (
            self.pass_percentage is not None
            and self.pass_percentage > 100
        ):
            errors["pass_percentage"] = (
                "Pass percentage cannot exceed 100."
            )

        if not isinstance(self.settings, dict):
            errors["settings"] = (
                "Game settings must be a valid JSON object."
            )

        if errors:
            raise ValidationError(errors)

    @property
    def question_count(self):
        return self.questions.count()

    @property
    def total_possible_score(self):
        return sum(
            question.points
            for question in self.questions.all()
        )


# ==========================================================
# GAME QUESTIONS AND ACTIVITIES
# ==========================================================

class GameQuestion(models.Model):

    class QuestionType(models.TextChoices):
        MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
        TRUE_FALSE = "true_false", "True or False"
        SHORT_ANSWER = "short_answer", "Short Answer"
        FILL_BLANK = "fill_blank", "Fill in the Blank"
        MATCHING = "matching", "Matching"
        ORDERING = "ordering", "Ordering"
        SPELLING = "spelling", "Spelling"
        INTERACTIVE = "interactive", "Interactive Activity"
        CONTENT = "content", "Instructional Content"

    content = models.ForeignKey(
        GameContent,
        on_delete=models.CASCADE,
        related_name="questions",
    )

    question_number = models.PositiveIntegerField(default=1)

    question_type = models.CharField(
        max_length=30,
        choices=QuestionType.choices,
        default=QuestionType.MULTIPLE_CHOICE,
    )

    prompt = models.TextField(
        help_text="The question, instruction or activity prompt.",
    )

    instruction = models.TextField(
        blank=True,
        help_text="Optional additional instruction for this activity.",
    )

    hint = models.TextField(
        blank=True,
        help_text="Optional hint displayed to students.",
    )

    explanation = models.TextField(
        blank=True,
        help_text="Explanation displayed after the student answers.",
    )

    image = models.ImageField(
        upload_to="play_learn/game_builder/questions/images/",
        blank=True,
        null=True,
    )

    audio = models.FileField(
        upload_to="play_learn/game_builder/questions/audio/",
        blank=True,
        null=True,
    )

    points = models.PositiveIntegerField(
        default=1,
        help_text="Points awarded for answering this activity correctly.",
    )

    time_limit_seconds = models.PositiveIntegerField(
        default=0,
        help_text="Set to 0 to use the overall game timer or no timer.",
    )

    is_required = models.BooleanField(default=True)

    is_published = models.BooleanField(default=True)

    data = models.JSONField(
        default=dict,
        blank=True,
        help_text=(
            "Additional activity-specific data. "
            "This must contain a JSON object."
        ),
    )

    order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "question_number", "id"]

        verbose_name = "Game Question"
        verbose_name_plural = "Game Questions"

        indexes = [
            models.Index(
                fields=["content", "is_published", "order"],
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=Q(question_number__gte=1),
                name="gamequestion_number_gte_1",
            ),
        ]

    def __str__(self):
        return (
            f"{self.content.game.name} - "
            f"Activity {self.question_number}"
        )

    def clean(self):
        super().clean()

        errors = {}

        if (
            self.question_number is not None
            and self.question_number < 1
        ):
            errors["question_number"] = (
                "Question number must be at least 1."
            )

        if not isinstance(self.data, dict):
            errors["data"] = (
                "Question data must be a valid JSON object."
            )

        if errors:
            raise ValidationError(errors)

    @property
    def answer_count(self):
        return self.answers.count()

    @property
    def correct_answer_count(self):
        return self.answers.filter(is_correct=True).count()


# ==========================================================
# GAME ANSWERS, OPTIONS AND MATCHING ITEMS
# ==========================================================

class GameAnswer(models.Model):

    question = models.ForeignKey(
        GameQuestion,
        on_delete=models.CASCADE,
        related_name="answers",
    )

    answer_text = models.TextField(
        blank=True,
        help_text=(
            "Text displayed for this answer. "
            "Can be empty when using an image or structured data."
        ),
    )

    image = models.ImageField(
        upload_to="play_learn/game_builder/answers/images/",
        blank=True,
        null=True,
    )

    audio = models.FileField(
        upload_to="play_learn/game_builder/answers/audio/",
        blank=True,
        null=True,
    )

    is_correct = models.BooleanField(default=False)

    match_key = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        help_text=(
            "Use the same matching key for items that belong together."
        ),
    )

    explanation = models.TextField(
        blank=True,
        help_text="Optional explanation for this answer.",
    )

    data = models.JSONField(
        default=dict,
        blank=True,
        help_text=(
            "Additional answer information such as coordinates, "
            "position, labels or activity-specific configuration. "
            "This must contain a JSON object."
        ),
    )

    order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]

        verbose_name = "Game Answer"
        verbose_name_plural = "Game Answers"

        indexes = [
            models.Index(
                fields=["question", "is_correct"],
            ),
            models.Index(
                fields=["question", "match_key"],
            ),
        ]

    def __str__(self):
        if self.answer_text:
            return self.answer_text[:100]

        if self.match_key:
            return f"Matching item: {self.match_key}"

        return f"Answer for {self.question}"

    def clean(self):
        super().clean()

        errors = {}

        if not isinstance(self.data, dict):
            errors["data"] = (
                "Answer data must be a valid JSON object."
            )

        if (
            not self.answer_text
            and not self.image
            and not self.audio
            and not self.match_key
            and not self.data
        ):
            errors["answer_text"] = (
                "Provide answer text, an image, audio, "
                "a matching key or structured answer data."
            )

        if errors:
            raise ValidationError(errors)
