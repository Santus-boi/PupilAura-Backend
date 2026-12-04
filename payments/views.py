"""
Payment views — checkout, callbacks, webhooks, token redemption.
"""

import json
import logging
import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import csrf_exempt

from payments.models import (
    ContentType,
    Currency,
    Gateway,
    Purchase,
    PurchaseSource,
    PurchaseStatus,
    WebhookEvent,
)

from payments.services import (
    create_checkout,
    get_price,
    has_access,
    redeem_token,
    verify_paystack,
    verify_paystack_signature,
    verify_stripe,
    verify_stripe_signature,
)

from enrollments.services import request_enrollment

logger = logging.getLogger(__name__)


CONTENT_TYPE_LABELS = {
    ContentType.SUBJECT: "Subject",
    ContentType.SCHOOL_CLASS: "School Class",
    ContentType.EXAM: "Examination",
    ContentType.EXAM_RESOURCE: "Exam Resource",
    ContentType.TECH_COURSE: "Tech Course",
    ContentType.TECH_MODULE: "Tech Module",
}

PROGRAMME_TYPE_MAPPING = {
    ContentType.SUBJECT: "school_subject",
    ContentType.SCHOOL_CLASS: "school_class",
    ContentType.EXAM: "exam",
    ContentType.EXAM_RESOURCE: "exam_resource",
    ContentType.TECH_COURSE: "tech_course",
    ContentType.TECH_MODULE: "tech_module",
}


def _request_programme_enrollment(user, content_type, content_id, is_free):
    """
    Create or update the central enrollment request.

    Free programmes activate immediately.
    Paid programmes remain pending until verified payment.
    """

    programme_type = PROGRAMME_TYPE_MAPPING.get(content_type)

    if not programme_type:
        raise ValueError(
            "This content type is not yet connected to central enrollment."
        )

    return request_enrollment(
        user,
        programme_type,
        content_id,
        is_free=is_free,
        notes="Created through the payment checkout flow.",
    )


def _safe_next_url(request, candidate):
    """
    Prevent external redirect URLs from being supplied through POST.
    """

    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate

    return "student_dashboard"


# ==============================================================
# CHECKOUT
# ==============================================================

@login_required
def checkout(request, content_type, content_id):
    """
    GET  — display checkout.
    POST — create a hosted payment session.

    Free programmes activate through central enrollment.
    Paid programmes remain pending until payment verification.
    """

    try:
        amount, currency, is_free = get_price(
            content_type,
            content_id,
        )
    except ValueError:
        messages.error(request, "This item could not be found.")
        return redirect("student_dashboard")

    try:
        enrollment = _request_programme_enrollment(
            request.user,
            content_type,
            content_id,
            is_free,
        )
    except Exception:
        logger.exception("Could not create programme enrollment.")
        messages.error(
            request,
            "Your enrollment request could not be processed.",
        )
        return redirect("student_dashboard")

    if enrollment.is_active:
        messages.info(
            request,
            "You already have active access to this programme.",
        )
        return redirect("student_dashboard")

    if is_free:
        messages.success(
            request,
            "Your free enrollment is now active.",
        )
        return redirect("student_dashboard")

    if request.method == "POST":
        selected_currency = request.POST.get(
            "currency",
            Currency.NGN,
        )

        selected_gateway = request.POST.get(
            "gateway",
            Gateway.PAYSTACK,
        )

        if selected_gateway == Gateway.PAYSTACK:
            selected_currency = Currency.NGN

        elif selected_gateway == Gateway.STRIPE:
            if selected_currency == Currency.NGN:
                selected_currency = Currency.USD

        else:
            messages.error(request, "Invalid payment method.")
            return redirect(request.path)

        try:
            payment_url = create_checkout(
                request.user,
                content_type,
                content_id,
                selected_currency,
                selected_gateway,
            )

            return redirect(payment_url)

        except Exception:
            logger.exception("Checkout error.")

            messages.error(
                request,
                "Payment could not be started. Please try again.",
            )

            return redirect(request.path)

    context = {
        "content_type": content_type,
        "content_id": content_id,
        "content_label": CONTENT_TYPE_LABELS.get(
            content_type,
            "Content",
        ),
        "amount": amount,
        "currency": currency,
        "nav_active": "courses",
    }

    return render(
        request,
        "payments/checkout.html",
        context,
    )


# ==============================================================
# TOKEN REDEMPTION
# ==============================================================

@login_required
def redeem(request):
    """
    POST-only promo code redemption.
    """

    if request.method != "POST":
        return redirect("student_dashboard")

    code = request.POST.get("code", "").strip()
    content_type = request.POST.get("content_type", "")
    content_id = request.POST.get("content_id", "")

    next_url = _safe_next_url(
        request,
        request.POST.get("next", ""),
    )

    if not (code and content_type and content_id):
        messages.error(
            request,
            "Please enter a valid promo code.",
        )
        return redirect(next_url)

    try:
        content_id = int(content_id)
    except (TypeError, ValueError):
        messages.error(request, "Invalid content reference.")
        return redirect(next_url)

    try:
        purchase = redeem_token(
            request.user,
            code,
            content_type,
            content_id,
        )

        messages.success(
            request,
            "Promo code applied successfully. Your access is active.",
        )

        return redirect(next_url)

    except ValueError as exc:
        messages.error(request, str(exc))
        return redirect(next_url)

    except Exception:
        logger.exception("Promo redemption error.")

        messages.error(
            request,
            "Something went wrong. Please try again.",
        )

        return redirect(next_url)


# ==============================================================
# PAYMENT SUCCESS
# ==============================================================

@login_required
def success(request):
    """
    Verify a gateway payment and display confirmation.

    IMPORTANT:
    The purchase owner is checked before contacting the verification
    service. A success URL alone never grants access.
    """

    gateway = request.GET.get("gateway", "").lower()
    reference = request.GET.get("reference", "").strip()
    session_id = request.GET.get("session_id", "").strip()

    if not reference:
        messages.error(
            request,
            "The payment reference is missing.",
        )
        return redirect("student_dashboard")

    purchase = Purchase.objects.filter(
        gateway_reference=reference,
        student=request.user,
    ).first()

    if not purchase:
        messages.error(
            request,
            "This payment reference does not belong to your account.",
        )
        return redirect("student_dashboard")

    if purchase.status == PurchaseStatus.REFUNDED:
        messages.error(
            request,
            "This purchase has been refunded.",
        )
        return redirect("student_dashboard")

    try:
        if gateway == Gateway.PAYSTACK:
            if purchase.gateway != Gateway.PAYSTACK:
                raise ValueError("Payment gateway mismatch.")

            verified_purchase = verify_paystack(reference)

        elif gateway == Gateway.STRIPE:
            if purchase.gateway != Gateway.STRIPE:
                raise ValueError("Payment gateway mismatch.")

            if not session_id:
                raise ValueError("Stripe session ID is missing.")

            verified_purchase = verify_stripe(session_id)

        else:
            raise ValueError("Unsupported payment gateway.")

        # Verify ownership again after server-side verification.
        if verified_purchase.student_id != request.user.id:
            logger.warning(
                "Payment ownership mismatch for purchase %s.",
                verified_purchase.pk,
            )

            messages.error(
                request,
                "This payment could not be confirmed for your account.",
            )

            return redirect("student_dashboard")

        if verified_purchase.status != PurchaseStatus.PAID:
            messages.error(
                request,
                "Payment has not been confirmed.",
            )
            return redirect("payments:cancel")

        return render(
            request,
            "payments/success.html",
            {"purchase": verified_purchase},
        )

    except Exception:
        logger.exception("Payment verification failed.")

        messages.error(
            request,
            "Payment could not be verified. If money was deducted, "
            "please contact support with your payment reference.",
        )

        return redirect("payments:cancel")


# ==============================================================
# PAYMENT CANCEL
# ==============================================================

@login_required
def cancel(request):
    reference = request.GET.get("reference", "").strip()

    purchase = None

    if reference:
        purchase = Purchase.objects.filter(
            gateway_reference=reference,
            student=request.user,
        ).first()

        if purchase and purchase.status == PurchaseStatus.PENDING:
            purchase.mark_failed("Cancelled by user.")

    return render(
        request,
        "payments/cancel.html",
        {"purchase": purchase},
    )


# ==============================================================
# PAYSTACK WEBHOOK
# ==============================================================

@csrf_exempt
def paystack_webhook(request):
    """
    Paystack server webhook verified using HMAC-SHA512.
    """

    if request.method != "POST":
        return JsonResponse(
            {"status": "method-not-allowed"},
            status=405,
        )

    raw_body = request.body
    signature = request.headers.get(
        "x-paystack-signature",
        "",
    )

    valid = verify_paystack_signature(
        raw_body,
        signature,
    )

    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except Exception:
        payload = {}

    data = payload.get("data", {}) or {}

    event_id = (
        str(payload.get("id", ""))
        or str(data.get("id", ""))
    )

    event_type = payload.get("event", "")
    reference = data.get("reference", "")

    event, _created = WebhookEvent.objects.get_or_create(
        gateway=WebhookEvent.Gateway.PAYSTACK,
        event_id=event_id or reference or "unknown",
        defaults={
            "event_type": event_type,
            "reference": reference,
            "payload": payload,
            "signature_valid": valid,
        },
    )

    if not valid:
        return JsonResponse(
            {"status": "invalid signature"},
            status=401,
        )

    if event.processed:
        return JsonResponse(
            {"status": "already processed"},
        )

    try:
        if event_type == "charge.success":
            if not reference:
                raise ValueError(
                    "Webhook has no payment reference."
                )

            verify_paystack(reference)

            event.processed = True
            event.error = ""

            event.save(
                update_fields=["processed", "error"],
            )

    except Exception as exc:
        logger.exception("Paystack webhook failed.")

        event.error = str(exc)
        event.save(update_fields=["error"])

        return JsonResponse(
            {"status": "error"},
            status=500,
        )

    return JsonResponse({"status": "ok"})


# ==============================================================
# STRIPE WEBHOOK
# ==============================================================

@csrf_exempt
def stripe_webhook(request):
    """
    Stripe server webhook verified using Stripe signature.
    """

    if request.method != "POST":
        return JsonResponse(
            {"status": "method-not-allowed"},
            status=405,
        )

    raw_body = request.body
    signature = request.headers.get(
        "stripe-signature",
        "",
    )

    valid = verify_stripe_signature(
        raw_body,
        signature,
    )

    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except Exception:
        payload = {}

    event_id = payload.get("id", "")
    event_type = payload.get("type", "")

    event, _created = WebhookEvent.objects.get_or_create(
        gateway=WebhookEvent.Gateway.STRIPE,
        event_id=event_id or "unknown",
        defaults={
            "event_type": event_type,
            "payload": payload,
            "signature_valid": valid,
        },
    )

    if not valid:
        return JsonResponse(
            {"status": "invalid signature"},
            status=401,
        )

    if event.processed:
        return JsonResponse(
            {"status": "already processed"},
        )

    try:
        if event_type == "checkout.session.completed":
            obj = (
                payload.get("data", {})
                .get("object", {})
            )

            session_id = obj.get("id", "")

            if session_id:
                verify_stripe(session_id)

                event.processed = True
                event.error = ""

                event.save(
                    update_fields=["processed", "error"],
                )

    except Exception as exc:
        logger.exception("Stripe webhook failed.")

        event.error = str(exc)
        event.save(update_fields=["error"])

        return JsonResponse(
            {"status": "error"},
            status=500,
        )

    return JsonResponse({"status": "ok"})


# ==============================================================
# MANUAL BANK TRANSFER
# ==============================================================

@login_required
def manual_transfer(request, content_type, content_id):
    """
    Records a manual bank-transfer intent.

    Manual transfer does not activate access.
    An administrator must verify the transfer and approve it.
    """

    if request.method != "POST":
        return redirect(
            "payments:checkout",
            content_type=content_type,
            content_id=content_id,
        )

    try:
        amount, _currency, is_free = get_price(
            content_type,
            content_id,
        )

    except ValueError:
        messages.error(
            request,
            "This item could not be found.",
        )
        return redirect("student_dashboard")

    try:
        enrollment = _request_programme_enrollment(
            request.user,
            content_type,
            content_id,
            is_free,
        )

    except Exception:
        logger.exception(
            "Manual transfer enrollment request failed."
        )

        messages.error(
            request,
            "Your enrollment request could not be processed.",
        )

        return redirect("student_dashboard")

    if enrollment.is_active:
        messages.info(
            request,
            "You already have active access to this programme.",
        )
        return redirect("student_dashboard")

    if is_free:
        messages.success(
            request,
            "Your free enrollment is now active.",
        )
        return redirect("student_dashboard")

    existing_purchase = Purchase.objects.filter(
        student=request.user,
        content_type=content_type,
        content_id=content_id,
        gateway=Gateway.MANUAL,
        status=PurchaseStatus.PENDING,
    ).order_by("-created_at").first()

    if existing_purchase:
        purchase = existing_purchase

    else:
        reference = (
            f"MANUAL-{uuid.uuid4().hex[:12].upper()}"
        )

        purchase = Purchase.objects.create(
            student=request.user,
            content_type=content_type,
            content_id=content_id,
            source=PurchaseSource.PAYMENT,
            amount=amount,
            currency=Currency.NGN,
            gateway=Gateway.MANUAL,
            status=PurchaseStatus.PENDING,
            gateway_reference=reference,
        )

    return render(
        request,
        "payments/manual_pending.html",
        {
            "purchase": purchase,
            "reference": purchase.gateway_reference,
            "amount": purchase.amount,
            "content_label": CONTENT_TYPE_LABELS.get(
                content_type,
                "Content",
            ),
            "content_id": content_id,
            "content_type": content_type,
        },
    )