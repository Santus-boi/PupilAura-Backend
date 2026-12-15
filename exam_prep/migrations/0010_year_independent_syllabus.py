
from django.db import migrations, models
import django.db.models.deletion


def migrate_syllabuses(apps, schema_editor):
    ExamSyllabus = apps.get_model("exam_prep", "ExamSyllabus")
    SyllabusTopic = apps.get_model("exam_prep", "SyllabusTopic")
    ExamResource = apps.get_model("exam_prep", "ExamResource")

    db = schema_editor.connection.alias

    # Group existing year-based syllabuses by subject.
    syllabuses = (
        ExamSyllabus.objects.using(db)
        .select_related("year_subject__subject", "year_subject__year")
        .order_by("id")
    )

    grouped = {}
    for syllabus in syllabuses:
        subject_id = syllabus.year_subject.subject_id
        grouped.setdefault(subject_id, []).append(syllabus)

    # Keep one syllabus per subject. Prefer published content,
    # then the most recent year, then the lowest primary key.
    for subject_id, records in grouped.items():
        records.sort(
            key=lambda item: (
                item.published,
                item.year_subject.year.year,
                -item.pk,
            ),
            reverse=True,
        )

        canonical = records[0]
        descriptions = [canonical.description] if canonical.description else []

        for duplicate in records[1:]:
            if duplicate.description and duplicate.description not in descriptions:
                descriptions.append(duplicate.description)

            # Preserve every topic and its related lessons/questions.
            SyllabusTopic.objects.using(db).filter(
                syllabus_id=duplicate.pk
            ).update(syllabus_id=canonical.pk)

        canonical.subject_id = subject_id

        if len(descriptions) > 1:
            canonical.description = "\n\n".join(descriptions)

        canonical.save(
            using=db,
            update_fields=["subject_id", "description"],
        )

        # Topics have been moved, so duplicate syllabus rows are safe to remove.
        for duplicate in records[1:]:
            duplicate.delete(using=db)

    # Only Past Questions retain an examination year.
    ExamResource.objects.using(db).exclude(
        resource_type="past_questions"
    ).update(year=None, year_subject=None)


class Migration(migrations.Migration):

    dependencies = [
        ("exam_prep", "0009_alter_examresource_year"),
    ]

    operations = [
        migrations.AddField(
            model_name="examsyllabus",
            name="subject",
            field=models.ForeignKey(
                null=True,
                blank=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="year_independent_syllabuses",
                to="exam_prep.examsubject",
            ),
        ),

        migrations.RunPython(
            migrate_syllabuses,
            migrations.RunPython.noop,
        ),

        migrations.RemoveField(
            model_name="examsyllabus",
            name="year_subject",
        ),

        migrations.AlterField(
            model_name="examsyllabus",
            name="subject",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="syllabus",
                to="exam_prep.examsubject",
            ),
        ),
    ]
