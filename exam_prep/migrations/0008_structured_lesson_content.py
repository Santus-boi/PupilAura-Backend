
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("exam_prep", "0007_publish_jamb_biology_cell_pilot"),
    ]

    operations = [

        migrations.AddField(
            model_name="topiclesson",
            name="main_image",
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to="exam_lessons/main/",
            ),
        ),

        migrations.CreateModel(
            name="LessonSection",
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
                    "section_type",
                    models.CharField(
                        choices=[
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
                        ],
                        max_length=30,
                    ),
                ),
                (
                    "title",
                    models.CharField(blank=True, max_length=255),
                ),
                (
                    "content",
                    models.TextField(blank=True),
                ),
                (
                    "order",
                    models.PositiveIntegerField(default=0),
                ),
                (
                    "lesson",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="sections",
                        to="exam_prep.topiclesson",
                    ),
                ),
            ],
            options={
                "ordering": ["order", "id"],
            },
        ),

        migrations.CreateModel(
            name="LessonTableColumn",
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
                    "heading",
                    models.CharField(max_length=150),
                ),
                (
                    "order",
                    models.PositiveIntegerField(default=0),
                ),
                (
                    "section",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="columns",
                        to="exam_prep.lessonsection",
                    ),
                ),
            ],
            options={
                "ordering": ["order", "id"],
            },
        ),

        migrations.CreateModel(
            name="LessonTableRow",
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
                    "order",
                    models.PositiveIntegerField(default=0),
                ),
                (
                    "section",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="rows",
                        to="exam_prep.lessonsection",
                    ),
                ),
            ],
            options={
                "ordering": ["order", "id"],
            },
        ),

        migrations.CreateModel(
            name="LessonTableCell",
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
                    "content",
                    models.TextField(blank=True),
                ),
                (
                    "column",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="cells",
                        to="exam_prep.lessontablecolumn",
                    ),
                ),
                (
                    "row",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="cells",
                        to="exam_prep.lessontablerow",
                    ),
                ),
            ],
        ),

        migrations.CreateModel(
            name="LessonImage",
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
                    "image",
                    models.ImageField(
                        upload_to="exam_lessons/illustrations/",
                    ),
                ),
                (
                    "caption",
                    models.CharField(blank=True, max_length=255),
                ),
                (
                    "alt_text",
                    models.CharField(max_length=255),
                ),
                (
                    "order",
                    models.PositiveIntegerField(default=0),
                ),
                (
                    "lesson",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="images",
                        to="exam_prep.topiclesson",
                    ),
                ),
                (
                    "section",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="images",
                        to="exam_prep.lessonsection",
                    ),
                ),
            ],
            options={
                "ordering": ["order", "id"],
            },
        ),
    ]
