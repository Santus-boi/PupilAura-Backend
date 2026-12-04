
from django.db import migrations


CLASS_DATA = [
    {
        "name": "Playgroup",
        "class_type": "playgroup",
        "min_age": 2,
        "max_age": 3,
        "order": 1,
    },
    {
        "name": "Nursery 1",
        "class_type": "nursery_1",
        "min_age": 3,
        "max_age": 4,
        "order": 2,
    },
    {
        "name": "Nursery 2",
        "class_type": "nursery_2",
        "min_age": 4,
        "max_age": 5,
        "order": 3,
    },
    {
        "name": "Nursery 3",
        "class_type": "nursery_3",
        "min_age": 5,
        "max_age": 6,
        "order": 4,
    },
]


def copy_nursery_curriculum(apps, schema_editor):
    db = schema_editor.connection.alias

    EducationLevel = apps.get_model("learning", "EducationLevel")
    SchoolClass = apps.get_model("learning", "SchoolClass")
    Subject = apps.get_model("learning", "Subject")
    Term = apps.get_model("learning", "Term")
    Week = apps.get_model("learning", "Week")
    Lesson = apps.get_model("learning", "Lesson")

    NurseryClass = apps.get_model("nursery", "NurseryClass")
    NurserySubject = apps.get_model("nursery", "NurserySubject")
    NurseryTerm = apps.get_model("nursery", "NurseryTerm")
    NurseryWeek = apps.get_model("nursery", "NurseryWeek")
    NurseryCurriculumLesson = apps.get_model(
        "nursery",
        "NurseryCurriculumLesson",
    )

    # Create the independent Nursery classes.
    independent_classes = {}

    for item in CLASS_DATA:
        nursery_class, _ = NurseryClass.objects.using(db).get_or_create(
            class_type=item["class_type"],
            defaults={
                "name": item["name"],
                "min_age": item["min_age"],
                "max_age": item["max_age"],
                "order": item["order"],
            },
        )

        independent_classes[item["name"]] = nursery_class

    # Find the old Nursery education level.
    nursery_level = (
        EducationLevel.objects.using(db)
        .filter(level_type="nursery")
        .order_by("id")
        .first()
    )

    if nursery_level is None:
        return

    old_classes = SchoolClass.objects.using(db).filter(
        education_level_id=nursery_level.id
    )

    # Copy each old class curriculum into its independent class.
    for old_class in old_classes:
        new_class = independent_classes.get(old_class.name)

        if new_class is None:
            continue

        old_subjects = Subject.objects.using(db).filter(
            school_class_id=old_class.id
        )

        for old_subject in old_subjects:
            new_subject, _ = NurserySubject.objects.using(db).get_or_create(
                nursery_class_id=new_class.id,
                name=old_subject.name,
                defaults={
                    "order": 0,
                    "is_active": True,
                },
            )

            old_terms = Term.objects.using(db).filter(
                subject_id=old_subject.id
            )

            for old_term in old_terms:
                new_term, _ = NurseryTerm.objects.using(db).get_or_create(
                    nursery_subject_id=new_subject.id,
                    term_type=old_term.term_type,
                    defaults={
                        "name": old_term.name,
                        "order": old_term.order,
                    },
                )

                old_weeks = Week.objects.using(db).filter(
                    term_id=old_term.id
                )

                for old_week in old_weeks:
                    new_week, _ = NurseryWeek.objects.using(db).get_or_create(
                        nursery_term_id=new_term.id,
                        number=old_week.number,
                        defaults={
                            "title": old_week.title,
                            "overview": old_week.overview,
                            "activities": old_week.activities,
                        },
                    )

                    old_lessons = Lesson.objects.using(db).filter(
                        week_id=old_week.id
                    )

                    for old_lesson in old_lessons:
                        NurseryCurriculumLesson.objects.using(db).get_or_create(
                            nursery_week_id=new_week.id,
                            title=old_lesson.title,
                            order=old_lesson.order,
                            defaults={
                                "description": old_lesson.description,
                                "objectives": old_lesson.objectives,
                                "content": old_lesson.content,
                                "examples": old_lesson.examples,
                                "key_points": old_lesson.key_points,
                                "activity": old_lesson.activity,
                                "practical": old_lesson.practical,
                                "published": old_lesson.published,
                            },
                        )


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0006_independent_nursery_models"),
        ("learning", "0014_curriculummaterial"),
    ]

    operations = [
        migrations.RunPython(
            copy_nursery_curriculum,
            migrations.RunPython.noop,
        ),
    ]
