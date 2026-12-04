
from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0008_add_independent_nursery_content_assignments"),
    ]

    operations = [

        # Remove constraints that still depend on legacy lesson progress.
        migrations.RemoveConstraint(
            model_name="nurseryprogress",
            name="unique_nursery_lesson_progress",
        ),

        migrations.RemoveConstraint(
            model_name="nurseryprogress",
            name="nursery_progress_one_target",
        ),

        # Remove the old Nursery lesson relationship.
        migrations.RemoveField(
            model_name="nurseryprogress",
            name="lesson",
        ),

        # Delete the legacy NurseryLesson model.
        migrations.DeleteModel(
            name="NurseryLesson",
        ),

        # Remove School World class assignments from Nursery stories.
        migrations.RemoveField(
            model_name="nurserystory",
            name="school_classes",
        ),

        # Remove School World class assignments from Nursery games.
        migrations.RemoveField(
            model_name="nurserygame",
            name="school_classes",
        ),

        # Enforce exactly one progress target: a story or a game.
        migrations.AddConstraint(
            model_name="nurseryprogress",
            constraint=models.CheckConstraint(
                condition=(
                    Q(story__isnull=False, game__isnull=True)
                    | Q(story__isnull=True, game__isnull=False)
                ),
                name="nursery_progress_one_target",
            ),
        ),
    ]
