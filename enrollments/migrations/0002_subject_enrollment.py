
from django.db import migrations, models
import django.db.models.deletion


def copy_course_to_subject(apps, schema_editor):
    # Always use the database currently being migrated.
    db_alias = schema_editor.connection.alias

    Enrollment = apps.get_model("enrollments", "Enrollment")
    Subject = apps.get_model("learning", "Subject")
    LessonProgress = apps.get_model(
        "enrollments",
        "LessonProgress",
    )

    enrollments = Enrollment.objects.using(db_alias).all()

    for enrollment in enrollments:
        subject_id = None

        progress = (
            LessonProgress.objects.using(db_alias)
            .filter(enrollment_id=enrollment.pk)
            .select_related("lesson__week__term__subject")
            .first()
        )

        if progress and progress.lesson_id:
            lesson = progress.lesson

            if lesson.week_id:
                week = lesson.week

                if week.term_id:
                    term = week.term

                    if term.subject_id:
                        subject_id = term.subject_id

        if not subject_id:
            subject = (
                Subject.objects.using(db_alias)
                .filter(name__iexact="Computer Studies")
                .first()
            )

            if subject:
                subject_id = subject.pk

        if subject_id:
            enrollment.subject_id = subject_id
            enrollment.save(
                using=db_alias,
                update_fields=["subject"],
            )


class Migration(migrations.Migration):

    dependencies = [
        ("enrollments", "0001_initial"),
        (
            "learning",
            "0010_remove_lesson_course_remove_lesson_resource_file_and_more",
        ),
    ]

    operations = [
        migrations.AddField(
            model_name="enrollment",
            name="subject",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="enrollments",
                to="learning.subject",
            ),
        ),

        migrations.RunPython(
            copy_course_to_subject,
            migrations.RunPython.noop,
        ),

        migrations.RemoveField(
            model_name="enrollment",
            name="course",
        ),

        migrations.AlterField(
            model_name="enrollment",
            name="subject",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="enrollments",
                to="learning.subject",
            ),
        ),

        migrations.AddConstraint(
            model_name="enrollment",
            constraint=models.UniqueConstraint(
                fields=["student", "subject"],
                name="unique_student_subject_enrollment",
            ),
        ),

        migrations.AlterModelOptions(
            name="enrollment",
            options={"ordering": ["-enrolled_at"]},
        ),

        migrations.AlterModelOptions(
            name="lessonprogress",
            options={"ordering": ["-completed_at"]},
        ),
    ]
