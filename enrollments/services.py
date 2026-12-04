
"""
Central programme enrollment and access-control services.

Core rules:
- A learner can hold multiple independent programme enrollments.
- Free enrollment activates immediately.
- Paid enrollment remains pending until payment is verified.
- Payment activation requires a paid Purchase belonging to the learner.
- Promo-token and administrator grants retain their correct source.
- A success-page redirect must never activate access.
"""

from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from .models import ProgrammeEnrollment


PROGRAMME_TYPES = {
    "nursery_class",
    "nursery_subject",
    "school_class",
    "school_subject",
    "tech_course",
    "tech_module",
    "exam_prep",
    "exam",
    "exam_resource",
    "course",
}


def _validate_programme(programme_type, programme_id):
    programme_type = str(programme_type or "").strip().lower()

    if programme_type not in PROGRAMME_TYPES:
        raise ValidationError(
            f"Unsupported programme type: {programme_type or 'empty'}."
        )

    try:
        programme_id = int(programme_id)
    except (TypeError, ValueError):
        raise ValidationError("A valid programme ID is required.")

    if programme_id <= 0:
        raise ValidationError("Programme ID must be greater than zero.")

    return programme_type, programme_id


def _require_user(user):
    if not user or not getattr(user, "is_authenticated", False):
        raise PermissionDenied("You must log in before enrolling.")

    if not getattr(user, "is_active", True):
        raise PermissionDenied("This account is inactive.")

    return user


def get_enrollment(user, programme_type, programme_id):
    """Return the learner's enrollment for one specific programme."""

    user = _require_user(user)
    programme_type, programme_id = _validate_programme(
        programme_type,
        programme_id,
    )

    return ProgrammeEnrollment.objects.filter(
        student=user,
        programme_type=programme_type,
        programme_id=programme_id,
    ).first()


def get_active_enrollment(user, programme_type, programme_id):
    """Return an active enrollment, or None."""

    enrollment = get_enrollment(
        user,
        programme_type,
        programme_id,
    )

    if enrollment and enrollment.is_active:
        return enrollment

    return None


def has_programme_access(user, programme_type, programme_id):
    """Check access to one specific programme."""

    if not user or not getattr(user, "is_authenticated", False):
        return False

    return get_active_enrollment(
        user,
        programme_type,
        programme_id,
    ) is not None


@transaction.atomic
def request_enrollment(
    user,
    programme_type,
    programme_id,
    *,
    is_free,
    notes="",
):
    """
    Create an enrollment request.

    is_free MUST come from trusted server-side pricing logic.

    Free programme: enrollment becomes active immediately.
    Paid programme: enrollment remains pending until verification.
    """

    user = _require_user(user)

    programme_type, programme_id = _validate_programme(
        programme_type,
        programme_id,
    )

    now = timezone.now()

    enrollment, created = ProgrammeEnrollment.objects.get_or_create(
        student=user,
        programme_type=programme_type,
        programme_id=programme_id,
        defaults={
            "status": (
                ProgrammeEnrollment.Status.ACTIVE
                if is_free
                else ProgrammeEnrollment.Status.PENDING
            ),
            "source": (
                ProgrammeEnrollment.Source.FREE
                if is_free
                else ProgrammeEnrollment.Source.PAYMENT
            ),
            "activated_at": now if is_free else None,
            "access_starts_at": now,
            "notes": notes,
        },
    )

    if not created and enrollment.is_active:
        return enrollment

    if is_free:
        enrollment.status = ProgrammeEnrollment.Status.ACTIVE
        enrollment.source = ProgrammeEnrollment.Source.FREE
        enrollment.activated_at = now
        enrollment.access_starts_at = now
        enrollment.access_expires_at = None
        enrollment.cancelled_at = None

        if notes:
            enrollment.notes = notes

        enrollment.save(
            update_fields=[
                "status",
                "source",
                "activated_at",
                "access_starts_at",
                "access_expires_at",
                "cancelled_at",
                "notes",
                "updated_at",
            ]
        )

    return enrollment


@transaction.atomic
def activate_verified_payment(purchase, duration_days=None):
    """
    Activate the correct programme after a verified purchase.

    The Purchase must already be marked PAID by a trusted
    payment verification or administrator approval process.
    """

    from payments.models import (
        ContentType,
        PurchaseSource,
        PurchaseStatus,
    )

    if not purchase:
        raise ValidationError("A valid purchase is required.")

    purchase = (
        purchase.__class__.objects
        .select_for_update()
        .select_related("student")
        .get(pk=purchase.pk)
    )

    if purchase.status != PurchaseStatus.PAID:
        raise PermissionDenied(
            "Access cannot be activated before payment is verified."
        )

    programme_mapping = {
        ContentType.SUBJECT: "school_subject",
        ContentType.SCHOOL_CLASS: "school_class",
        ContentType.EXAM: "exam",
        ContentType.EXAM_RESOURCE: "exam_resource",
        ContentType.TECH_COURSE: "tech_course",
        ContentType.TECH_MODULE: "tech_module",
        ContentType.NURSERY_CLASS: "nursery_class",
    }

    programme_type = programme_mapping.get(purchase.content_type)

    if not programme_type:
        raise ValidationError(
            "This purchase type is not connected to programme enrollment."
        )

    programme_type, programme_id = _validate_programme(
        programme_type,
        purchase.content_id,
    )

    source_mapping = {
        PurchaseSource.PAYMENT: ProgrammeEnrollment.Source.PAYMENT,
        PurchaseSource.PROMO_TOKEN: ProgrammeEnrollment.Source.PROMO_TOKEN,
        PurchaseSource.ADMIN_GRANT: ProgrammeEnrollment.Source.ADMIN_GRANT,
    }

    enrollment_source = source_mapping.get(purchase.source)

    if not enrollment_source:
        raise ValidationError(
            "This purchase has an unsupported enrollment source."
        )

    enrollment, _ = ProgrammeEnrollment.objects.get_or_create(
        student=purchase.student,
        programme_type=programme_type,
        programme_id=programme_id,
        defaults={
            "status": ProgrammeEnrollment.Status.PENDING,
            "source": enrollment_source,
        },
    )

    # Never overwrite an existing active enrollment.
    if enrollment.is_active:
        return enrollment

    now = timezone.now()

    enrollment.status = ProgrammeEnrollment.Status.ACTIVE
    enrollment.source = enrollment_source
    enrollment.activated_at = now
    enrollment.access_starts_at = now
    enrollment.access_expires_at = purchase.access_expires_at
    enrollment.cancelled_at = None

    enrollment.save(
        update_fields=[
            "status",
            "source",
            "activated_at",
            "access_starts_at",
            "access_expires_at",
            "cancelled_at",
            "updated_at",
        ]
    )

    return enrollment


@transaction.atomic
def grant_admin_enrollment(
    user,
    programme_type,
    programme_id,
    *,
    duration_days=None,
    reason="",
):
    """Grant access manually through trusted administrator code."""

    user = _require_user(user)

    programme_type, programme_id = _validate_programme(
        programme_type,
        programme_id,
    )

    if duration_days is not None:
        try:
            duration_days = int(duration_days)
        except (TypeError, ValueError):
            raise ValidationError("Invalid enrollment duration.")

        if duration_days <= 0:
            raise ValidationError(
                "Enrollment duration must be greater than zero."
            )

    now = timezone.now()

    enrollment, _ = ProgrammeEnrollment.objects.get_or_create(
        student=user,
        programme_type=programme_type,
        programme_id=programme_id,
        defaults={
            "status": ProgrammeEnrollment.Status.PENDING,
            "source": ProgrammeEnrollment.Source.ADMIN_GRANT,
        },
    )

    enrollment.status = ProgrammeEnrollment.Status.ACTIVE
    enrollment.source = ProgrammeEnrollment.Source.ADMIN_GRANT
    enrollment.activated_at = now
    enrollment.access_starts_at = now
    enrollment.cancelled_at = None

    enrollment.access_expires_at = (
        now + timedelta(days=duration_days)
        if duration_days is not None
        else None
    )

    if reason:
        enrollment.notes = (
            f"{enrollment.notes}\n{reason}".strip()
        )

    enrollment.save(
        update_fields=[
            "status",
            "source",
            "activated_at",
            "access_starts_at",
            "access_expires_at",
            "cancelled_at",
            "notes",
            "updated_at",
        ]
    )

    return enrollment


def require_programme_access(user, programme_type, programme_id):
    """
    Raise PermissionDenied when the learner has no active access.
    """

    enrollment = get_active_enrollment(
        user,
        programme_type,
        programme_id,
    )

    if not enrollment:
        raise PermissionDenied(
            "Enrollment is required to access this programme."
        )

    return enrollment
