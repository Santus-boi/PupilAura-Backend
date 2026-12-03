from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .services import send_verification_email


@login_required
def verification_pending(request):
    """
    Display the verification page for the currently signed-in user.
    The account email is read directly from request.user.
    """

    if request.user.email_verified:
        messages.success(
            request,
            "Your email address is already verified.",
        )
        return redirect("student_dashboard")

    return render(
        request,
        "accounts/verification_pending.html",
    )


@login_required
@require_POST
def resend_verification(request):
    """
    Resend verification to the signed-in user's email.
    The user does not need to enter their email again.
    """

    user = request.user

    if user.email_verified:
        messages.info(
            request,
            "Your email address is already verified.",
        )
        return redirect("student_dashboard")

    throttle_key = f"resend-verification:{user.pk}"

    if cache.get(throttle_key):
        messages.info(
            request,
            "Please wait before requesting another verification email.",
        )
        return redirect("accounts:verification_pending")

    cache.set(throttle_key, True, timeout=60)

    try:
        send_verification_email(user, request)

    except Exception:
        messages.error(
            request,
            "We could not send your verification email. "
            "Please try again later.",
        )

    else:
        messages.success(
            request,
            f"A verification email has been sent to {user.email}.",
        )

    return redirect("accounts:verification_pending")