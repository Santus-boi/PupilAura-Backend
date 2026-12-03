
from django.db import migrations, models
import django.db.models.deletion


def prepare_existing_accounts(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    db = schema_editor.connection.alias

    # Preserve existing accounts that were created before
    # email verification became mandatory.
    User.objects.using(db).filter(
        email_verified=False
    ).update(email_verified=True)

    # The phone column must already allow NULL before this update.
    User.objects.using(db).filter(
        phone_number=""
    ).update(phone_number=None)


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0007_user_username_and_parent_role"),
    ]

    operations = [

        migrations.AddField(
            model_name="user",
            name="email_verified",
            field=models.BooleanField(default=False),
        ),

        migrations.AddField(
            model_name="user",
            name="phone_verified",
            field=models.BooleanField(default=False),
        ),

        # First make the existing database column nullable.
        # Do not add uniqueness yet.
        migrations.AlterField(
            model_name="user",
            name="phone_number",
            field=models.CharField(
                max_length=20,
                null=True,
                blank=True,
            ),
        ),

        # Now it is safe to convert empty strings to NULL.
        migrations.RunPython(
            prepare_existing_accounts,
            migrations.RunPython.noop,
        ),

        # Add uniqueness after cleaning existing empty values.
        migrations.AlterField(
            model_name="user",
            name="phone_number",
            field=models.CharField(
                max_length=20,
                unique=True,
                null=True,
                blank=True,
            ),
        ),

        migrations.CreateModel(
            name="PhoneVerificationChallenge",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "code_hash",
                    models.CharField(max_length=128),
                ),
                (
                    "expires_at",
                    models.DateTimeField(),
                ),
                (
                    "attempts",
                    models.PositiveSmallIntegerField(default=0),
                ),
                (
                    "consumed",
                    models.BooleanField(default=False),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True),
                ),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="phone_verification_challenges",
                        to="accounts.user",
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
                "indexes": [
                    models.Index(
                        fields=["user", "consumed", "expires_at"],
                        name="accounts_ph_user_id_9b1d6f_idx",
                    ),
                ],
            },
        ),
    ]
