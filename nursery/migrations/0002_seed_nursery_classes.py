from django.db import migrations


def create_nursery_classes(apps, schema_editor):
    EducationLevel = apps.get_model("learning", "EducationLevel")
    SchoolClass = apps.get_model("learning", "SchoolClass")

    db = schema_editor.connection.alias

    nursery_level = (
        EducationLevel.objects.using(db)
        .filter(level_type="nursery")
        .order_by("id")
        .first()
    )

    if nursery_level is None:
        nursery_level = EducationLevel.objects.using(db).create(
            name="Nursery",
            level_type="nursery",
            order=0,
        )

    classes = [
        ("Playgroup", 1),
        ("Nursery 1", 2),
        ("Nursery 2", 3),
        ("Nursery 3", 4),
    ]

    for class_name, class_order in classes:
        SchoolClass.objects.using(db).get_or_create(
            name=class_name,
            education_level_id=nursery_level.id,
            defaults={
                "order": class_order,
                "price": 0,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("nursery", "0001_initial"),
        ("learning", "0014_curriculummaterial"),
    ]

    operations = [
        migrations.RunPython(
            create_nursery_classes,
            migrations.RunPython.noop,
        ),
    ]