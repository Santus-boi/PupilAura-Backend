import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        (
            "play_learn",
            "0005_cartoonstory_cartoonstory_min_age_lte_max_age_and_more",
        ),
    ]

    operations = [
        migrations.CreateModel(
            name="GameContent",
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
                (
                    "game_format",
                    models.CharField(
                        choices=[
                            ("multiple_choice", "Multiple Choice"),
                            ("true_false", "True or False"),
                            ("short_answer", "Short Answer"),
                            ("fill_blanks", "Fill in the Blanks"),
                            ("spelling", "Spelling Challenge"),
                            ("word_matching", "Word Matching"),
                            ("vocabulary", "Vocabulary"),
                            ("sentence_building", "Sentence Building"),
                            ("arithmetic", "Arithmetic Challenge"),
                            ("number_sequence", "Number Sequences"),
                            ("memory_match", "Memory Matching"),
                            ("picture_matching", "Picture Matching"),
                            ("puzzle", "Puzzle"),
                            ("drag_drop", "Drag and Drop"),
                            ("sorting", "Sorting"),
                            ("labeling", "Image Labeling"),
                            ("classification", "Classification"),
                            ("diagram_labeling", "Science Diagram Labeling"),
                            ("story_challenge", "Story-Based Challenge"),
                            ("sequence_ordering", "Sequence Ordering"),
                            ("custom", "Custom Interactive Game"),
                        ],
                        default="multiple_choice",
                        max_length=40,
                    ),
                ),
                (
                    "instructions",
                    models.TextField(
                        blank=True,
                        help_text="Instructions displayed to students before gameplay.",
                    ),
                ),
                (
                    "introduction",
                    models.TextField(
                        blank=True,
                        help_text="Optional introduction displayed before the game begins.",
                    ),
                ),
                (
                    "completion_message",
                    models.TextField(
                        blank=True,
                        help_text="Message displayed when the student completes the game.",
                    ),
                ),
                (
                    "time_limit_seconds",
                    models.PositiveIntegerField(
                        default=0,
                        help_text="Set to 0 for no overall time limit.",
                    ),
                ),
                (
                    "max_attempts",
                    models.PositiveIntegerField(
                        default=0,
                        help_text="Set to 0 to allow unlimited attempts.",
                    ),
                ),
                (
                    "pass_percentage",
                    models.PositiveSmallIntegerField(
                        default=50,
                        help_text="Minimum percentage required to pass.",
                    ),
                ),
                ("shuffle_questions", models.BooleanField(default=False)),
                ("shuffle_answers", models.BooleanField(default=False)),
                ("show_feedback", models.BooleanField(default=True)),
                ("show_explanations", models.BooleanField(default=True)),
                ("allow_retry", models.BooleanField(default=True)),
                ("show_correct_answers", models.BooleanField(default=True)),
                (
                    "settings",
                    models.JSONField(
                        blank=True,
                        default=dict,
                        help_text=(
                            "Additional game-format configuration. "
                            "This must contain a JSON object."
                        ),
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "game",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="game_content",
                        to="play_learn.playgame",
                    ),
                ),
            ],
            options={
                "verbose_name": "Game Content",
                "verbose_name_plural": "Game Contents",
                "ordering": ["game__order", "game__name"],
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(pass_percentage__lte=100),
                        name="gamecontent_pass_percentage_lte_100",
                    ),
                ],
            },
        ),

        migrations.CreateModel(
            name="GameQuestion",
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
                ("question_number", models.PositiveIntegerField(default=1)),
                (
                    "question_type",
                    models.CharField(
                        choices=[
                            ("multiple_choice", "Multiple Choice"),
                            ("true_false", "True or False"),
                            ("short_answer", "Short Answer"),
                            ("fill_blank", "Fill in the Blank"),
                            ("matching", "Matching"),
                            ("ordering", "Ordering"),
                            ("spelling", "Spelling"),
                            ("interactive", "Interactive Activity"),
                            ("content", "Instructional Content"),
                        ],
                        default="multiple_choice",
                        max_length=30,
                    ),
                ),
                (
                    "prompt",
                    models.TextField(
                        help_text="The question, instruction or activity prompt.",
                    ),
                ),
                (
                    "instruction",
                    models.TextField(
                        blank=True,
                        help_text="Optional additional instruction for this activity.",
                    ),
                ),
                (
                    "hint",
                    models.TextField(
                        blank=True,
                        help_text="Optional hint displayed to students.",
                    ),
                ),
                (
                    "explanation",
                    models.TextField(
                        blank=True,
                        help_text="Explanation displayed after the student answers.",
                    ),
                ),
                (
                    "image",
                    models.ImageField(
                        blank=True,
                        null=True,
                        upload_to="play_learn/game_builder/questions/images/",
                    ),
                ),
                (
                    "audio",
                    models.FileField(
                        blank=True,
                        null=True,
                        upload_to="play_learn/game_builder/questions/audio/",
                    ),
                ),
                (
                    "points",
                    models.PositiveIntegerField(
                        default=1,
                        help_text="Points awarded for answering this activity correctly.",
                    ),
                ),
                (
                    "time_limit_seconds",
                    models.PositiveIntegerField(
                        default=0,
                        help_text="Set to 0 to use the overall game timer or no timer.",
                    ),
                ),
                ("is_required", models.BooleanField(default=True)),
                ("is_published", models.BooleanField(default=True)),
                (
                    "data",
                    models.JSONField(
                        blank=True,
                        default=dict,
                        help_text=(
                            "Additional activity-specific data. "
                            "This must contain a JSON object."
                        ),
                    ),
                ),
                ("order", models.PositiveIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "content",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="questions",
                        to="play_learn.gamecontent",
                    ),
                ),
            ],
            options={
                "verbose_name": "Game Question",
                "verbose_name_plural": "Game Questions",
                "ordering": ["order", "question_number", "id"],
                "indexes": [
                    models.Index(
                        fields=["content", "is_published", "order"],
                        name="pl_gq_pub_ord_idx",
                    ),
                ],
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(question_number__gte=1),
                        name="gamequestion_number_gte_1",
                    ),
                ],
            },
        ),

        migrations.CreateModel(
            name="GameAnswer",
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
                (
                    "answer_text",
                    models.TextField(
                        blank=True,
                        help_text=(
                            "Text displayed for this answer. "
                            "Can be empty when using an image or structured data."
                        ),
                    ),
                ),
                (
                    "image",
                    models.ImageField(
                        blank=True,
                        null=True,
                        upload_to="play_learn/game_builder/answers/images/",
                    ),
                ),
                (
                    "audio",
                    models.FileField(
                        blank=True,
                        null=True,
                        upload_to="play_learn/game_builder/answers/audio/",
                    ),
                ),
                ("is_correct", models.BooleanField(default=False)),
                (
                    "match_key",
                    models.CharField(
                        blank=True,
                        db_index=True,
                        help_text=(
                            "Use the same matching key for items that belong together."
                        ),
                        max_length=100,
                    ),
                ),
                (
                    "explanation",
                    models.TextField(
                        blank=True,
                        help_text="Optional explanation for this answer.",
                    ),
                ),
                (
                    "data",
                    models.JSONField(
                        blank=True,
                        default=dict,
                        help_text=(
                            "Additional answer information such as coordinates, "
                            "position, labels or activity-specific configuration. "
                            "This must contain a JSON object."
                        ),
                    ),
                ),
                ("order", models.PositiveIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "question",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="answers",
                        to="play_learn.gamequestion",
                    ),
                ),
            ],
            options={
                "verbose_name": "Game Answer",
                "verbose_name_plural": "Game Answers",
                "ordering": ["order", "id"],
                "indexes": [
                    models.Index(
                        fields=["question", "is_correct"],
                        name="pl_ga_q_correct_idx",
                    ),
                    models.Index(
                        fields=["question", "match_key"],
                        name="pl_ga_q_match_idx",
                    ),
                ],
            },
        ),
    ]