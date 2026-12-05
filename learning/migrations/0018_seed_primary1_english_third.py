from django.db import migrations

from learning.management.commands.seed_primary1_english_third import CURRICULUM


def seed_primary1_english_third(apps, schema_editor):
    EducationLevel = apps.get_model("learning", "EducationLevel")
    SchoolClass = apps.get_model("learning", "SchoolClass")
    Subject = apps.get_model("learning", "Subject")
    Term = apps.get_model("learning", "Term")
    Week = apps.get_model("learning", "Week")
    Lesson = apps.get_model("learning", "Lesson")

    level = EducationLevel.objects.get(name="Primary")

    school_class = SchoolClass.objects.get(
        name="Primary 1",
        education_level=level,
    )

    subject = Subject.objects.get(
        name="English Studies",
        school_class=school_class,
    )

    term, _ = Term.objects.get_or_create(
        subject=subject,
        term_type="third",
        defaults={
            "name": "Third Term",
            "order": 3,
        },
    )

    for item in CURRICULUM:
        week, _ = Week.objects.update_or_create(
            term=term,
            number=item["week"],
            defaults={
                "title": item["title"],
                "overview": item["overview"],
            },
        )

        Lesson.objects.update_or_create(
            week=week,
            order=1,
            defaults={
                "title": item["lesson"],
                "description": item["overview"],
                "objectives": (
                    "Pupils should be able to identify, explain "
                    "and use the English language skills taught."
                ),
                "content": item["content"].strip(),
                "examples": item["examples"].strip(),
                "key_points": item["overview"],
                "activity": item["activity"],
                "practical": item["practical"],
                "published": False,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("learning", "0017_seed_primary1_english_second"),
    ]

    operations = [
        migrations.RunPython(
            seed_primary1_english_third,
            migrations.RunPython.noop,
        ),
    ]