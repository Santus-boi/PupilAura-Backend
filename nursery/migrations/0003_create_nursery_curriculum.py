
from django.db import migrations


SUBJECTS = [
    "Language and Literacy",
    "Numeracy",
    "Basic Science and Discovery",
    "Social and Emotional Development",
    "Health, Hygiene and Safety",
    "Creative Arts and Music",
    "Physical Development",
    "Moral and Religious Education",
    "Early Digital Awareness",
]

TERMS = [
    ("First Term", "first", 1),
    ("Second Term", "second", 2),
    ("Third Term", "third", 3),
]


def create_nursery_curriculum(apps, schema_editor):
    EducationLevel = apps.get_model("learning", "EducationLevel")
    SchoolClass = apps.get_model("learning", "SchoolClass")
    Subject = apps.get_model("learning", "Subject")
    Term = apps.get_model("learning", "Term")

    db = schema_editor.connection.alias

    nursery_level = EducationLevel.objects.using(db).filter(
        level_type="nursery"
    ).first()

    if nursery_level is None:
        return

    nursery_classes = SchoolClass.objects.using(db).filter(
        education_level_id=nursery_level.id
    )

    for school_class in nursery_classes:

        for subject_name in SUBJECTS:
            subject, _ = Subject.objects.using(db).get_or_create(
                name=subject_name,
                school_class_id=school_class.id,
                defaults={"price": 0},
            )

            for term_name, term_type, order in TERMS:
                Term.objects.using(db).get_or_create(
                    subject_id=subject.id,
                    term_type=term_type,
                    defaults={
                        "name": term_name,
                        "order": order,
                    },
                )


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0002_seed_nursery_classes"),
        ("learning", "0014_curriculummaterial"),
    ]

    operations = [
        migrations.RunPython(
            create_nursery_curriculum,
            migrations.RunPython.noop,
        ),
    ]
