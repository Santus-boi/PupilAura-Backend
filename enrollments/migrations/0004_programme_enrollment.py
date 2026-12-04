import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("enrollments", "0003_remove_enrollment_unique_student_course_enrollment_and_more"),
        ("accounts", "0008_account_verification"),
    ]

    operations = [
        migrations.CreateModel(
            name="ProgrammeEnrollment",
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
                    "programme_type",
                    models.CharField(
                        db_index=True,
                        help_text=(
                            "Programme category, such as nursery_class, "
                            "school_subject, tech_course or exam_resource."
                        ),
                        max_length=50,
                    ),
                ),
                (
                    "programme_id",
                    models.PositiveBigIntegerField(
                        help_text="Primary key of the selected programme."
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("pending", "Pending"),
                            ("active", "Active"),
                            ("expired", "Expired"),
                            ("cancelled", "Cancelled"),
                            ("revoked", "Revoked"),
                        ],
                        db_index=True,
                        default="pending",
                        max_length=20,
                    ),
                ),
                (
                    "source",
                    models.CharField(
                        choices=[
                            ("free", "Free Enrollment"),
                            ("payment", "Verified Payment"),
                            ("promo_token", "Promo Token"),
                            ("admin_grant", "Administrator Grant"),
                            (
                                "migration",
                                "Existing Enrollment Migration",
                            ),
                        ],
                        default="payment",
                        max_length=20,
                    ),
                ),
                (
                    "enrolled_at",
                    models.DateTimeField(auto_now_add=True),
                ),
                (
                    "access_starts_at",
                    models.DateTimeField(
                        default=django.utils.timezone.now,
                    ),
                ),
                (
                    "access_expires_at",
                    models.DateTimeField(
                        blank=True,
                        help_text=(
                            "Leave blank for lifetime access. "
                            "Paid access may have an expiry date."
                        ),
                        null=True,
                    ),
                ),
                (
                    "activated_at",
                    models.DateTimeField(
                        blank=True,
                        null=True,
                    ),
                ),
                (
                    "cancelled_at",
                    models.DateTimeField(
                        blank=True,
                        null=True,
                    ),
                ),
                (
                    "notes",
                    models.TextField(blank=True),
                ),
                (
                    "created_at",
                    models.DateTimeField(auto_now_add=True),
                ),
                (
                    "updated_at",
                    models.DateTimeField(auto_now=True),
                ),
                (
                    "student",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="programme_enrollments",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-enrolled_at"],
                "indexes": [
                    models.Index(
                        fields=["student", "status"],
                        name="prog_access_user_status",
                    ),
                    models.Index(
                        fields=[
                            "programme_type",
                            "programme_id",
                            "status",
                        ],
                        name="prog_access_target_idx",
                    ),
                ],
                "constraints": [
                    models.UniqueConstraint(
                        fields=[
                            "student",
                            "programme_type",
                            "programme_id",
                        ],
                        name="unique_programme_enrollment",
                    ),
                ],
            },
        ),
    ]