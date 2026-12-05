from django.db import migrations

from learning.management.commands.seed_primary1_english import CURRICULUM


def seed_primary1_english(apps, schema_editor):
    EducationLevel = apps.get_model("learning", "EducationLevel")
    SchoolClass = apps.get_model("learning", "SchoolClass")
    Subject = apps.get_model("learning", "Subject")
    Term = apps.get_model("learning", "Term")
    Week = apps.get_model("learning", "Week")
    Lesson = apps.get_model("learning", "Lesson")

    level, _ = EducationLevel.objects.get_or_create(
        name="Primary",
        defaults={
            "level_type": "primary",
            "order": 2,
        },
    )

    school_class, _ = SchoolClass.objects.get_or_create(
        name="Primary 1",
        education_level=level,
        defaults={"order": 1},
    )

    subject, _ = Subject.objects.get_or_create(
        name="English Studies",
        school_class=school_class,
    )

    term, _ = Term.objects.get_or_create(
        term_type="first",
        subject=subject,
        defaults={
            "name": "First Term",
            "order": 1,
        },
    )

    for week_data in CURRICULUM:
        week, _ = Week.objects.update_or_create(
            term=term,
            number=week_data["week"],
            defaults={
                "title": week_data["title"],
                "overview": week_data["overview"],
            },
        )

        for index, lesson_data in enumerate(
            week_data["lessons"], start=1
        ):
            Lesson.objects.update_or_create(
                week=week,
                order=index,
                defaults={
                    "title": lesson_data["title"],
                    "description": lesson_data["description"],
                    "objectives": lesson_data["objectives"].strip(),
                    "content": lesson_data["content"].strip(),
                    "examples": lesson_data["examples"].strip(),
                    "key_points": lesson_data["key_points"].strip(),
                    "activity": lesson_data["activity"].strip(),
                    "practical": lesson_data["practical"].strip(),
                    "published": False,
                },
            )


class Migration(migrations.Migration):

    dependencies = [
        ("learning", "0015_seed_school_curriculum"),
    ]

    operations = [
        migrations.RunPython(
            seed_primary1_english,
            migrations.RunPython.noop,
        ),
    ]