
from django.db import migrations, models


def populate_usernames(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    database = schema_editor.connection.alias

    users = User.objects.using(database).all().order_by("id")

    for user in users:
        if user.username:
            continue

        email_prefix = (user.email or "").split("@")[0].lower()

        base = "".join(
            char for char in email_prefix
            if char.isalnum() or char in "._-"
        )[:140]

        base = base or "student"
        username = base
        counter = 1

        while User.objects.using(database).filter(
            username__iexact=username
        ).exists():
            username = f"{base}{counter}"
            counter += 1

        User.objects.using(database).filter(
            pk=user.pk
        ).update(username=username)


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0006_alter_user_role"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="username",
            field=models.CharField(
                max_length=150,
                unique=True,
                null=True,
                blank=True,
            ),
        ),

        migrations.RunPython(
            populate_usernames,
            migrations.RunPython.noop,
        ),

        migrations.AlterField(
            model_name="user",
            name="username",
            field=models.CharField(
                max_length=150,
                unique=True,
            ),
        ),

        migrations.AlterField(
            model_name="user",
            name="role",
            field=models.CharField(
                max_length=20,
                choices=[
                    ("student", "Student"),
                    ("parent", "Parent / Guardian"),
                    ("admin", "Admin"),
                ],
                default="student",
            ),
        ),
    ]
