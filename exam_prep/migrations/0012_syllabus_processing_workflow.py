
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("exam_prep", "0011_examsyllabus_pdf_file"),
    ]

    operations = [
        migrations.AddField(
            model_name="examsyllabus",
            name="processing_status",
            field=models.CharField(
                choices=[
                    ("not_processed", "Not Processed"),
                    ("processing", "Processing"),
                    ("processed", "Processed"),
                    ("reviewed", "Reviewed"),
                    ("failed", "Failed"),
                ],
                default="not_processed",
                max_length=20,
                db_index=True,
            ),
        ),
        migrations.AddField(
            model_name="examsyllabus",
            name="extracted_text",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="examsyllabus",
            name="processing_error",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="examsyllabus",
            name="processed_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
