
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("exam_prep", "0010_year_independent_syllabus"),
    ]

    operations = [
        migrations.AddField(
            model_name="examsyllabus",
            name="pdf_file",
            field=models.FileField(
                blank=True,
                null=True,
                upload_to="exam_syllabi/%Y/%m/",
            ),
        ),
    ]
