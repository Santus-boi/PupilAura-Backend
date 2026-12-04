from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0007_copy_curriculum_to_independent_nursery"),
    ]

    operations = [
        migrations.AddField(
            model_name="nurserystory",
            name="nursery_classes",
            field=models.ManyToManyField(
                blank=True,
                related_name="stories",
                to="nursery.nurseryclass",
            ),
        ),
        migrations.AddField(
            model_name="nurserygame",
            name="nursery_classes",
            field=models.ManyToManyField(
                blank=True,
                related_name="games",
                to="nursery.nurseryclass",
            ),
        ),
    ]