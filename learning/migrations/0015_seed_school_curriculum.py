
from django.db import migrations


LEVELS = [
    {
        "name": "Primary",
        "type": "primary",
        "order": 2,
        "classes": {
            f"Primary {n}": [
                "English Studies",
                "Mathematics",
                "Basic Science and Technology",
                "National Values Education",
                "Social Studies",
                "Cultural and Creative Arts",
                "Physical and Health Education",
                "Computer Studies",
                "Christian Religious Studies",
                "Islamic Studies",
                "French",
                "Agricultural Science",
                "Pre-Vocational Studies",
                "Security Education",
            ]
            for n in range(1, 7)
        },
    },
    {
        "name": "Junior Secondary",
        "type": "jss",
        "order": 3,
        "classes": {
            f"JSS {n}": [
                "English Studies",
                "Mathematics",
                "Basic Science",
                "Basic Technology",
                "Social Studies",
                "Civic Education",
                "Business Studies",
                "Computer Studies",
                "Cultural and Creative Arts",
                "Physical and Health Education",
                "Agricultural Science",
                "French",
                "Christian Religious Studies",
                "Islamic Studies",
                "Home Economics",
                "Security Education",
            ]
            for n in range(1, 4)
        },
    },
    {
        "name": "Senior Secondary",
        "type": "ss",
        "order": 4,
        "classes": {
            "SSS 1": [
                "English Language",
                "Mathematics",
                "Civic Education",
                "Biology",
                "Chemistry",
                "Physics",
                "Agricultural Science",
                "Economics",
                "Government",
                "Literature in English",
                "Commerce",
                "Financial Accounting",
                "Geography",
                "Computer Studies",
                "Further Mathematics",
                "Technical Drawing",
                "Christian Religious Studies",
                "Islamic Studies",
                "History",
                "Home Management",
                "Food and Nutrition",
            ],
            "SSS 2": [
                "English Language",
                "Mathematics",
                "Civic Education",
                "Biology",
                "Chemistry",
                "Physics",
                "Agricultural Science",
                "Economics",
                "Government",
                "Literature in English",
                "Commerce",
                "Financial Accounting",
                "Geography",
                "Computer Studies",
                "Further Mathematics",
                "Technical Drawing",
                "Christian Religious Studies",
                "Islamic Studies",
                "History",
                "Home Management",
                "Food and Nutrition",
            ],
            "SSS 3": [
                "English Language",
                "Mathematics",
                "Civic Education",
                "Biology",
                "Chemistry",
                "Physics",
                "Agricultural Science",
                "Economics",
                "Government",
                "Literature in English",
                "Commerce",
                "Financial Accounting",
                "Geography",
                "Computer Studies",
                "Further Mathematics",
                "Technical Drawing",
                "Christian Religious Studies",
                "Islamic Studies",
                "History",
                "Home Management",
                "Food and Nutrition",
            ],
        },
    },
]


TERMS = [
    ("first", "First Term", 1),
    ("second", "Second Term", 2),
    ("third", "Third Term", 3),
]


def seed_curriculum(apps, schema_editor):
    EducationLevel = apps.get_model("learning", "EducationLevel")
    SchoolClass = apps.get_model("learning", "SchoolClass")
    Subject = apps.get_model("learning", "Subject")
    Term = apps.get_model("learning", "Term")
    Week = apps.get_model("learning", "Week")

    created_classes = 0
    created_subjects = 0
    created_terms = 0
    created_weeks = 0

    for level_data in LEVELS:
        level, _ = EducationLevel.objects.get_or_create(
            name=level_data["name"],
            defaults={
                "level_type": level_data["type"],
                "order": level_data["order"],
            },
        )

        for class_name, subject_names in level_data["classes"].items():
            school_class, class_created = SchoolClass.objects.get_or_create(
                name=class_name,
                education_level=level,
                defaults={"order": int(class_name.split()[-1])},
            )

            if class_created:
                created_classes += 1

            for subject_name in subject_names:
                subject, subject_created = Subject.objects.get_or_create(
                    name=subject_name,
                    school_class=school_class,
                )

                if subject_created:
                    created_subjects += 1

                for term_type, term_name, term_order in TERMS:
                    term, term_created = Term.objects.get_or_create(
                        term_type=term_type,
                        subject=subject,
                        defaults={
                            "name": term_name,
                            "order": term_order,
                        },
                    )

                    if term_created:
                        created_terms += 1

                    for week_number in range(1, 14):
                        if week_number == 13:
                            title = "Revision and Examination"
                        else:
                            title = f"Week {week_number}"

                        _, week_created = Week.objects.get_or_create(
                            term=term,
                            number=week_number,
                            defaults={"title": title},
                        )

                        if week_created:
                            created_weeks += 1

    print(
        "School curriculum seeding completed: "
        f"{created_classes} classes, "
        f"{created_subjects} subjects, "
        f"{created_terms} terms, "
        f"{created_weeks} weeks created."
    )


class Migration(migrations.Migration):

    dependencies = [
        ("learning", "0014_curriculummaterial"),
    ]

    operations = [
        migrations.RunPython(
            seed_curriculum,
            migrations.RunPython.noop,
        ),
    ]
