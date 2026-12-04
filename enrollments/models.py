from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from accounts.models import StudentProfile
from learning.models import Subject, Lesson


class Enrollment(models.Model):
    """
    Legacy school-subject enrollment.

    Retained to preserve existing student records and lesson progress.
    New platform-wide enrollments use ProgrammeEnrollment.
    """

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="enrollments",
        null=True,
        blank=True,
    )

    enrolled_at = models.DateTimeField(
        auto_now_add=True,
    )

    completed = models.BooleanField(
        default=False,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "subject"],
                name="unique_student_subject_enrollment",
            )
        ]
        ordering = ["-enrolled_at"]

    def __str__(self):
        subject_name = (
            self.subject.name if self.subject else "No subject"
        )
        return f"{self.student.user.email} - {subject_name}"


class LessonProgress(models.Model):
    """
    Progress record for the legacy school-subject enrollment system.
    """

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="lesson_progress",
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="student_progress",
    )

    completed = models.BooleanField(
        default=False,
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "lesson"],
                name="unique_lesson_progress",
            )
        ]
        ordering = ["-completed_at"]

    def clean(self):
        if not self.lesson_id or not self.enrollment_id:
            return

        lesson_subject_id = (
            self.lesson.week.term.subject_id
            if (
                self.lesson.week
                and self.lesson.week.term
            )
            else None
        )

        if (
            lesson_subject_id
            and lesson_subject_id != self.enrollment.subject_id
        ):
            raise ValidationError({
                "lesson": (
                    "This lesson does not belong to "
                    "the subject for this enrollment."
                )
            })

    def __str__(self):
        return (
            f"{self.enrollment.student.user.email} - "
            f"{self.lesson.title}"
        )


class ProgrammeEnrollment(models.Model):
    """
    Central platform-wide enrollment and access record.

    A learner can have multiple independent enrollments.

    programme_type identifies the kind of programme, for example:
        nursery_class
        school_class
        school_subject
        tech_course
        tech_module
        exam_prep
        exam_resource

    programme_id stores the primary key of the selected programme.

    This intentionally uses a generic programme reference instead
    of a ForeignKey to one learning app. That allows the central
    enrollment system to support different apps without creating
    circular model dependencies.

    Payment verification and enrollment activation must be handled
    by the enrollment/payment services, never by a success URL alone.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACTIVE = "active", "Active"
        EXPIRED = "expired", "Expired"
        CANCELLED = "cancelled", "Cancelled"
        REVOKED = "revoked", "Revoked"

    class Source(models.TextChoices):
        FREE = "free", "Free Enrollment"
        PAYMENT = "payment", "Verified Payment"
        PROMO_TOKEN = "promo_token", "Promo Token"
        ADMIN_GRANT = "admin_grant", "Administrator Grant"
        MIGRATION = "migration", "Existing Enrollment Migration"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="programme_enrollments",
    )

    programme_type = models.CharField(
        max_length=50,
        db_index=True,
        help_text=(
            "Programme category, such as nursery_class, "
            "school_subject, tech_course or exam_resource."
        ),
    )

    programme_id = models.PositiveBigIntegerField(
        help_text="Primary key of the selected programme.",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )

    source = models.CharField(
        max_length=20,
        choices=Source.choices,
        default=Source.PAYMENT,
    )

    enrolled_at = models.DateTimeField(
        auto_now_add=True,
    )

    access_starts_at = models.DateTimeField(
        default=timezone.now,
    )

    access_expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=(
            "Leave blank for lifetime access. "
            "Paid access may have an expiry date."
        ),
    )

    activated_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    cancelled_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    notes = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-enrolled_at"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "student",
                    "programme_type",
                    "programme_id",
                ],
                name="unique_programme_enrollment",
            )
        ]

        indexes = [
            models.Index(
                fields=[
                    "student",
                    "status",
                ],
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
        ]

    def __str__(self):
        return (
            f"{self.student.email} - "
            f"{self.programme_type} #{self.programme_id} - "
            f"{self.status}"
        )

    @property
    def is_active(self):
        """
        True only when the enrollment is active and its
        access period has started and has not expired.
        """

        if self.status != self.Status.ACTIVE:
            return False

        now = timezone.now()

        if self.access_starts_at and self.access_starts_at > now:
            return False

        if (
            self.access_expires_at
            and self.access_expires_at <= now
        ):
            return False

        return True

    def activate(self, duration_days=None):
        """
        Activate this enrollment.

        duration_days=None means lifetime access.
        This method must only be called after the relevant
        free-enrollment rule or verified payment has succeeded.
        """

        now = timezone.now()

        self.status = self.Status.ACTIVE
        self.activated_at = now
        self.access_starts_at = now

        if duration_days is None:
            self.access_expires_at = None
        else:
            if duration_days <= 0:
                raise ValueError(
                    "Enrollment duration must be greater than zero."
                )

            self.access_expires_at = (
                now + timezone.timedelta(days=duration_days)
            )

        self.save(
            update_fields=[
                "status",
                "activated_at",
                "access_starts_at",
                "access_expires_at",
                "updated_at",
            ]
        )

    def revoke(self, reason=""):
        """
        Revoke access without deleting the enrollment history.
        """

        self.status = self.Status.REVOKED
        self.cancelled_at = timezone.now()

        if reason:
            self.notes = (
                f"{self.notes}\n{reason}".strip()
            )

        self.save(
            update_fields=[
                "status",
                "cancelled_at",
                "notes",
                "updated_at",
            ]
        )