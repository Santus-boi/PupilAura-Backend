
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("exam_prep", "0008_structured_lesson_content"),
    ]

    operations = [
        migrations.AlterField(
            model_name="examresource",
            name="year",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="resources",
                to="exam_prep.examyear",
            ),
        ),
    ]
