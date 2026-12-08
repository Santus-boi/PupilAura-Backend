
"""
Business logic for PupilAura payments.

Payment verification is performed server-to-server.
A verified payment activates the matching central programme
enrollment and preserves legacy enrollment records.
"""

import hashlib
import hmac
import logging
from decimal import Decimal

import requests

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.urls import reverse

from payments.models import (
    ContentType,
    Currency,
    Gateway,
    PromoToken,
    Purchase,
    PurchaseSource,
    PurchaseStatus,
)

logger = logging.getLogger(__name__)

DEFAULT_DURATION_DAYS = getattr(
    settings,
    "PAYMENT_DEFAULT_DURATION_DAYS",
    90,
)

PAYSTACK_INIT_URL = "https://api.paystack.co/transaction/initialize"
PAYSTACK_VERIFY_URL = "https://api.paystack.co/transaction/verify/{}"
STRIPE_CHECKOUT_URL = "https://api.stripe.com/v1/checkout/sessions"


# ==============================================================
# CONTENT LOOKUP
# ==============================================================

def _model_for(content_type):
    if content_type == ContentType.SUBJECT:
        from learning.models import Subject
        return Subject

    if content_type == ContentType.SCHOOL_CLASS:
        from learning.models import SchoolClass
        return SchoolClass

    if content_type == ContentType.EXAM:
        from exam_prep.models import Exam
        return Exam

    if content_type == ContentType.EXAM_RESOURCE:
        from exam_prep.models import ExamResource
        return ExamResource

    if content_type == ContentType.TECH_COURSE:
        from tech.models import TechCourse
        return TechCourse

    if content_type == ContentType.TECH_MODULE:
        from tech.models import TechModule
        return TechModule

    if content_type == ContentType.NURSERY_CLASS:
        from nursery.models import NurseryClass
        return NurseryClass

    raise ValueError(f"Unknown content type: {content_type}")


def get_price(content_type, content_id):
    """
    Return (amount, currency_hint, is_free).

    Inactive Nursery classes cannot be purchased.
    """

    Model = _model_for(content_type)

    try:
        item = Model.objects.get(pk=content_id)
    except Model.DoesNotExist:
        raise ValueError(
            f"{content_type} #{content_id} does not exist."
        )

    if (
        content_type == ContentType.NURSERY_CLASS
        and not item.is_active
    ):
        raise ValueError(
            "This Nursery class is currently unavailable."
        )

    amount = getattr(item, "price", None) or Decimal("0.00")
    is_free = amount <= Decimal("0.00")

    return amount, Currency.NGN, is_free


# ==============================================================
# ACCESS CHECK
# ==============================================================

class AccessResult:
    def __init__(self, has_access, purchase=None, days_remaining=None):
        self.has_access = has_access
        self.purchase = purchase
        self.days_remaining = days_remaining

    def __bool__(self):
        return self.has_access


def has_access(student, content_type, content_id):
    """
    Check whether a learner has access to an item.

    Nursery class access is controlled exclusively by the
    central ProgrammeEnrollment service.
    """

    if content_type == ContentType.NURSERY_CLASS:
        from enrollments.services import has_programme_access

        return AccessResult(
            has_programme_access(
                student,
                "nursery_class",
                content_id,
            )
        )

    try:
        _amount, _currency, is_free = get_price(
            content_type,
            content_id,
        )
    except ValueError:
        return AccessResult(False)

    if is_free:
        return AccessResult(True)

    purchase = (
        Purchase.objects
        .filter(
            student=student,
            content_type=content_type,
            content_id=content_id,
            status=PurchaseStatus.PAID,
        )
        .order_by("-access_expires_at")
        .first()
    )

    if not purchase or not purchase.is_active:
        return AccessResult(False)

    return AccessResult(
        has_access=True,
        purchase=purchase,
        days_remaining=purchase.days_remaining,
    )


# ==============================================================
# CHECKOUT
# ==============================================================


def create_checkout(student, content_type, content_id, currency, gateway):
    """Create or reuse a pending hosted checkout session."""

    amount, _hint, is_free = get_price(
        content_type,
        content_id,
    )

    if is_free:
        raise ValueError("This item is free — no checkout required.")

    if gateway not in (Gateway.PAYSTACK, Gateway.STRIPE):
        raise ValueError("Unsupported payment gateway.")

    if gateway == Gateway.PAYSTACK:
        currency = Currency.NGN

    if gateway == Gateway.STRIPE and currency == Currency.NGN:
        raise ValueError(
            "Stripe checkout requires a supported foreign currency."
        )

    existing = has_access(student, content_type, content_id)

    if existing.has_access:
        raise ValueError("You already have access to this item.")

    # Reuse an existing pending checkout for the same purchase.
    pending_purchases = Purchase.objects.filter(
        student=student,
        content_type=content_type,
        content_id=content_id,
        gateway=gateway,
        currency=currency,
        status=PurchaseStatus.PENDING,
        source=PurchaseSource.PAYMENT,
    ).order_by("-created_at")

    for pending in pending_purchases:
        if pending.checkout_url:
            return pending.checkout_url

        # Old or incomplete pending records have no reusable URL.
        pending.mark_failed(
            "Previous checkout session could not be reused."
        )

    purchase = Purchase.objects.create(
        student=student,
        content_type=content_type,
        content_id=content_id,
        source=PurchaseSource.PAYMENT,
        amount=amount,
        currency=currency,
        gateway=gateway,
        status=PurchaseStatus.PENDING,
    )

    try:
        if gateway == Gateway.PAYSTACK:
            return _paystack_init(purchase)

        return _stripe_init(purchase)

    except Exception as exc:
        logger.exception(
            "Checkout creation failed for purchase %s",
            purchase.id,
        )
        purchase.mark_failed(str(exc))
        raise



# ==============================================================
# PAYSTACK
# ==============================================================


def _paystack_init(purchase):
    reference = _build_reference(purchase)

    purchase.gateway_reference = reference
    purchase.save(update_fields=["gateway_reference"])

    callback_url = (
        settings.SITE_URL
        + reverse("payments:success")
        + f"?gateway=paystack&reference={reference}"
    )

    payload = {
        "email": purchase.student.email,
        "amount": int(purchase.amount * 100),
        "currency": purchase.currency,
        "reference": reference,
        "callback_url": callback_url,
    }

    response = requests.post(
        PAYSTACK_INIT_URL,
        json=payload,
        headers={
            "Authorization": (
                f"Bearer {settings.PAYSTACK_SECRET_KEY}"
            ),
            "Content-Type": "application/json",
        },
        timeout=20,
    )

    response.raise_for_status()
    data = response.json()

    if not data.get("status"):
        raise ValueError(
            f"Paystack initialization failed: "
            f"{data.get('message', 'Unknown error')}"
        )

    authorization_url = data.get("data", {}).get("authorization_url")

    if not authorization_url:
        raise ValueError("Paystack did not return a checkout URL.")

    purchase.checkout_url = authorization_url
    purchase.save(update_fields=["checkout_url"])

    return authorization_url

def verify_paystack(reference):
    """
    Verify Paystack directly.

    Checks:
    - Successful gateway response
    - Exact transaction reference
    - Expected amount
    - Expected currency
    - Correct gateway and pending purchase
    """

    if not reference:
        raise ValueError("Payment reference is required.")

    response = requests.get(
        PAYSTACK_VERIFY_URL.format(reference),
        headers={
            "Authorization": (
                f"Bearer {settings.PAYSTACK_SECRET_KEY}"
            ),
        },
        timeout=20,
    )

    response.raise_for_status()
    data = response.json()

    if not data.get("status"):
        raise ValueError("Paystack verification failed.")

    result = data.get("data", {})

    if result.get("status") != "success":
        raise ValueError(
            f"Payment not successful: {result.get('status')}"
        )

    if result.get("reference") != reference:
        raise ValueError("Payment reference mismatch.")

    with transaction.atomic():
        purchase = (
            Purchase.objects
            .select_for_update()
            .filter(gateway_reference=reference)
            .first()
        )

        if not purchase:
            raise ValueError("No purchase matches this reference.")

        if purchase.gateway != Gateway.PAYSTACK:
            raise ValueError("Payment gateway mismatch.")

        expected_amount = int(purchase.amount * 100)

        if int(result.get("amount", -1)) != expected_amount:
            raise ValueError("Payment amount does not match the purchase.")

        if result.get("currency", "").upper() != purchase.currency.upper():
            raise ValueError("Payment currency does not match the purchase.")

        if purchase.status == PurchaseStatus.REFUNDED:
            raise ValueError("This purchase has been refunded.")

        if purchase.status != PurchaseStatus.PAID:
            purchase.mark_paid(DEFAULT_DURATION_DAYS)

        grant_access(purchase)

        return purchase


# ==============================================================
# STRIPE
# ==============================================================


def _stripe_init(purchase):
    reference = _build_reference(purchase)

    purchase.gateway_reference = reference
    purchase.save(update_fields=["gateway_reference"])

    success_url = (
        settings.SITE_URL
        + reverse("payments:success")
        + "?gateway=stripe&reference="
        + reference
        + "&session_id={CHECKOUT_SESSION_ID}"
    )

    cancel_url = (
        settings.SITE_URL
        + reverse("payments:cancel")
        + f"?reference={reference}"
    )

    payload = {
        "mode": "payment",
        "success_url": success_url,
        "cancel_url": cancel_url,
        "customer_email": purchase.student.email,
        "client_reference_id": reference,
        "line_items[0][price_data][currency]": (
            purchase.currency.lower()
        ),
        "line_items[0][price_data][unit_amount]": int(
            purchase.amount * 100
        ),
        "line_items[0][price_data][product_data][name]": (
            f"PupilAura — {purchase.get_content_type_display()}"
        ),
        "line_items[0][quantity]": 1,
    }

    response = requests.post(
        STRIPE_CHECKOUT_URL,
        data=payload,
        headers={
            "Authorization": (
                f"Bearer {settings.STRIPE_SECRET_KEY}"
            ),
        },
        timeout=20,
    )

    response.raise_for_status()
    data = response.json()

    checkout_url = data.get("url")

    if not checkout_url:
        raise ValueError("Stripe did not return a checkout URL.")

    purchase.checkout_url = checkout_url
    purchase.save(update_fields=["checkout_url"])

    return checkout_url


def verify_stripe(session_id):
    """
    Verify Stripe directly and compare the returned session
    against the original purchase.
    """

    if not session_id:
        raise ValueError("Stripe session ID is required.")

    response = requests.get(
        f"{STRIPE_CHECKOUT_URL}/{session_id}",
        headers={
            "Authorization": (
                f"Bearer {settings.STRIPE_SECRET_KEY}"
            ),
        },
        timeout=20,
    )

    response.raise_for_status()
    data = response.json()

    if data.get("payment_status") != "paid":
        raise ValueError("Stripe payment has not been completed.")

    reference = data.get("client_reference_id", "")

    if not reference:
        raise ValueError("Stripe session has no purchase reference.")

    with transaction.atomic():
        purchase = (
            Purchase.objects
            .select_for_update()
            .filter(gateway_reference=reference)
            .first()
        )

        if not purchase:
            raise ValueError("No purchase matches this Stripe session.")

        if purchase.gateway != Gateway.STRIPE:
            raise ValueError("Payment gateway mismatch.")

        if purchase.status == PurchaseStatus.REFUNDED:
            raise ValueError("This purchase has been refunded.")

        if data.get("mode") != "payment":
            raise ValueError("Unexpected Stripe checkout mode.")

        if data.get("currency", "").upper() != purchase.currency.upper():
            raise ValueError("Payment currency does not match the purchase.")

        expected_amount = int(purchase.amount * 100)

        if int(data.get("amount_total", -1)) != expected_amount:
            raise ValueError("Payment amount does not match the purchase.")

        if purchase.status != PurchaseStatus.PAID:
            purchase.mark_paid(DEFAULT_DURATION_DAYS)

        grant_access(purchase)

        return purchase


# ==============================================================
# PROMO TOKEN REDEMPTION
# ==============================================================

@transaction.atomic
def redeem_token(student, code, content_type, content_id):
    """Redeem a single-use promo token for one programme."""

    code = (code or "").strip().upper()

    if not code:
        raise ValueError("Enter a valid promo code.")

    try:
        token = (
            PromoToken.objects
            .select_for_update()
            .get(code=code, student=student)
        )
    except PromoToken.DoesNotExist:
        raise ValueError("This promo code is not valid for your account.")

    if not token.is_valid:
        raise ValueError(
            "This promo code has already been used or expired."
        )

    amount, _currency, _is_free = get_price(
        content_type,
        content_id,
    )

    if (
        token.max_item_price is not None
        and amount > token.max_item_price
    ):
        raise ValueError(
            "This item is not eligible for this promo code."
        )

    existing = has_access(student, content_type, content_id)

    if existing.has_access:
        raise ValueError("You already have access to this item.")

    purchase = token.redeem(
        content_type,
        content_id,
        amount=amount,
    )

    purchase.mark_paid(DEFAULT_DURATION_DAYS)
    grant_access(purchase)

    return purchase


# ==============================================================
# CENTRAL AND LEGACY ACCESS GRANTS
# ==============================================================

def grant_access(purchase):
    """
    Activate central ProgrammeEnrollment after a paid purchase.

    Legacy enrollment records are also maintained temporarily
    for compatibility with existing dashboards and modules.
    """

    if purchase.status != PurchaseStatus.PAID:
        raise ValidationError(
            "Cannot grant access for an unpaid purchase."
        )

    from enrollments.services import activate_verified_payment

    activate_verified_payment(purchase)

    if purchase.content_type == ContentType.SUBJECT:
        _grant_subject(purchase)

    elif purchase.content_type == ContentType.TECH_COURSE:
        _grant_tech_course(purchase)


def _grant_subject(purchase):
    from accounts.models import StudentProfile
    from enrollments.models import Enrollment
    from learning.models import Subject

    try:
        subject = Subject.objects.get(pk=purchase.content_id)
    except Subject.DoesNotExist:
        logger.warning(
            "Subject %s not found for purchase %s",
            purchase.content_id,
            purchase.id,
        )
        return

    try:
        profile = StudentProfile.objects.get(user=purchase.student)
    except StudentProfile.DoesNotExist:
        logger.warning(
            "No StudentProfile for %s",
            purchase.student.email,
        )
        return

    Enrollment.objects.get_or_create(
        student=profile,
        subject=subject,
    )


def _grant_tech_course(purchase):
    from tech.models import TechCourse, TechEnrollment

    try:
        course = TechCourse.objects.get(pk=purchase.content_id)
    except TechCourse.DoesNotExist:
        logger.warning(
            "TechCourse %s not found for purchase %s",
            purchase.content_id,
            purchase.id,
        )
        return

    TechEnrollment.objects.get_or_create(
        student=purchase.student,
        course=course,
    )



def revoke_access(purchase, reason="Purchase refunded"):
    """
    Revoke the central programme enrollment after a refund.

    If another valid paid purchase still grants access to the
    same item, preserve access and synchronize its expiry.
    """

    from django.db.models import Q
    from django.utils import timezone
    from enrollments.models import ProgrammeEnrollment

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
        return

    now = timezone.now()

    other_paid = Purchase.objects.filter(
        student=purchase.student,
        content_type=purchase.content_type,
        content_id=purchase.content_id,
        status=PurchaseStatus.PAID,
    ).exclude(pk=purchase.pk).filter(
        Q(access_expires_at__isnull=True)
        | Q(access_expires_at__gt=now)
    )

    enrollment = ProgrammeEnrollment.objects.filter(
        student=purchase.student,
        programme_type=programme_type,
        programme_id=purchase.content_id,
    ).first()

    if not enrollment:
        return

    # Do not revoke access granted independently by an admin
    # or promo token.
    if enrollment.source != ProgrammeEnrollment.Source.PAYMENT:
        return

    remaining = other_paid.order_by("-access_expires_at").first()

    if remaining:
        enrollment.status = ProgrammeEnrollment.Status.ACTIVE
        enrollment.access_starts_at = now
        enrollment.access_expires_at = remaining.access_expires_at
        enrollment.cancelled_at = None

        enrollment.save(update_fields=[
            "status",
            "access_starts_at",
            "access_expires_at",
            "cancelled_at",
            "updated_at",
        ])
        return

    enrollment.revoke(reason)


# ==============================================================
# WEBHOOK SIGNATURE VERIFICATION
# ==============================================================

def verify_paystack_signature(raw_body, signature_header):
    if not signature_header:
        return False

    expected = hmac.new(
        settings.PAYSTACK_SECRET_KEY.encode("utf-8"),
        raw_body,
        hashlib.sha512,
    ).hexdigest()

    return hmac.compare_digest(expected, signature_header)


def verify_stripe_signature(raw_body, signature_header):
    try:
        import stripe
    except ImportError:
        logger.error("stripe library not installed")
        return False

    try:
        stripe.Webhook.construct_event(
            payload=raw_body,
            sig_header=signature_header,
            secret=settings.STRIPE_WEBHOOK_SECRET,
        )
        return True
    except Exception:
        return False


# ==============================================================
# HELPERS
# ==============================================================

def _build_reference(purchase):
    return f"PA-{purchase.public_id.hex[:16]}"
