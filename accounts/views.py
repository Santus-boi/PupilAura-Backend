
import re

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .models import User, StudentProfile
from .services import (
    create_phone_otp,
    send_verification_email,
    verify_email_token,
    verify_phone_otp,
)


USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")
PHONE_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")
OTP_PATTERN = re.compile(r"^\d{6}$")


def _dashboard_redirect(user):
    """
    Send each account type to its permitted destination.

    Parent portal is not released yet, so parent accounts must
    not be sent to the student dashboard.
    """
    if user.role == User.Role.ADMIN:
        return redirect("/admin-dashboard/")

    if user.role == User.Role.PARENT:
        return redirect("accounts:user_login")

    return redirect("student_dashboard")


def _render_login(request):
    return render(request, "accounts/login.html")


def _render_register(request):
    return render(request, "accounts/register.html")


def register(request):
    """
    Public registration is student-only.
    Role values submitted by clients are never trusted.
    """
    if request.user.is_authenticated:
        if request.user.role == User.Role.PARENT:
            logout(request)
            messages.info(
                request,
                "The Parent Portal is not available yet.",
            )
            return redirect("accounts:user_login")

        return _dashboard_redirect(request.user)

    if request.method != "POST":
        return _render_register(request)

    username = request.POST.get("username", "").strip()
    email = request.POST.get("email", "").strip().lower()
    phone_number = request.POST.get("phone_number", "").strip()
    password = request.POST.get("password", "")
    confirm_password = request.POST.get("confirm_password", "")

    if not username or not email or not password:
        messages.error(
            request,
            "Username, email and password are required.",
        )
        return _render_register(request)

    if not USERNAME_PATTERN.fullmatch(username):
        messages.error(
            request,
            "Username must be 3–30 characters and contain only "
            "letters, numbers, dots, underscores or hyphens.",
        )
        return _render_register(request)

    if phone_number and not PHONE_PATTERN.fullmatch(phone_number):
        messages.error(
            request,
            "Enter your phone number in international format, "
            "for example +2348012345678.",
        )
        return _render_register(request)

    if password != confirm_password:
        messages.error(request, "Passwords do not match.")
        return _render_register(request)

    if User.objects.filter(email__iexact=email).exists():
        messages.error(request, "That email is already registered.")
        return _render_register(request)

    if User.objects.filter(username__iexact=username).exists():
        messages.error(request, "That username is already taken.")
        return _render_register(request)

    if phone_number and User.objects.filter(
        phone_number=phone_number
    ).exists():
        messages.error(
            request,
            "That phone number is already attached to an account.",
        )
        return _render_register(request)

    try:
        validate_password(password)
    except ValidationError as error:
        for message in error.messages:
            messages.error(request, message)
        return _render_register(request)

    try:
        with transaction.atomic():
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                phone_number=phone_number or None,
                role=User.Role.STUDENT,
                email_verified=False,
                phone_verified=False,
            )

            StudentProfile.objects.create(user=user)

    except IntegrityError:
        messages.error(
            request,
            "An account already exists with one of those details.",
        )
        return _render_register(request)

    try:
        send_verification_email(user, request)

    except Exception:
        messages.warning(
            request,
            "Your account was created, but the verification email "
            "could not be sent. Use Resend verification after "
            "email delivery is available.",
        )

    else:
        messages.success(
            request,
            "Account created successfully. Check your email and "
            "verify your address before logging in.",
        )

    return redirect("accounts:user_login")


def user_login(request):
    if request.user.is_authenticated:
        if request.user.role == User.Role.PARENT:
            logout(request)
            messages.info(
                request,
                "The Parent Portal is not available yet.",
            )
            return redirect("accounts:user_login")

        return _dashboard_redirect(request.user)

    if request.method != "POST":
        return _render_login(request)

    identifier = request.POST.get(
        "login_identifier",
        "",
    ).strip()

    password = request.POST.get("password", "")

    if not identifier or not password:
        messages.error(
            request,
            "Enter your username, email or verified phone number "
            "and password.",
        )
        return _render_login(request)

    user = authenticate(
        request,
        login_identifier=identifier,
        password=password,
    )

    if user is None:
        possible_user = User.objects.filter(
            email__iexact=identifier,
        ).first()

        if possible_user and not possible_user.email_verified:
            messages.error(
                request,
                "Verify your email address before logging in. "
                "You can request another verification email.",
            )
        else:
            messages.error(
                request,
                "Invalid login details, or your account is not "
                "verified or active.",
            )

        return _render_login(request)

    if user.role == User.Role.PARENT:
        messages.info(
            request,
            "Parent sign-in will be available when the Parent "
            "Portal is released.",
        )
        return _render_login(request)

    login(request, user)

    return _dashboard_redirect(user)


def verify_email(request, token):
    user, status = verify_email_token(token)

    if status == "expired":
        messages.error(
            request,
            "That verification link has expired. Request a new one.",
        )

    elif status != "success":
        messages.error(
            request,
            "That verification link is invalid.",
        )

    else:
        messages.success(
            request,
            "Your email address has been verified. You can now log in.",
        )

    return redirect("accounts:user_login")


@require_POST
def resend_verification(request):
    email = request.POST.get("email", "").strip().lower()

    if not email:
        messages.error(
            request,
            "Enter your account email address.",
        )
        return redirect("accounts:user_login")

    throttle_key = f"resend-verification:{email}"

    if cache.get(throttle_key):
        messages.success(
            request,
            "If an unverified account exists for that email, "
            "a verification message will be sent.",
        )
        return redirect("accounts:user_login")

    cache.set(throttle_key, True, timeout=60)

    user = User.objects.filter(
        email__iexact=email,
        email_verified=False,
        is_active=True,
    ).first()

    if user:
        try:
            send_verification_email(user, request)
        except Exception:
            pass

    messages.success(
        request,
        "If an unverified account exists for that email, "
        "a verification message will be sent.",
    )

    return redirect("accounts:user_login")


@login_required
@require_POST
def send_phone_verification(request):
    user = request.user

    if user.role != User.Role.STUDENT:
        messages.error(
            request,
            "Phone verification is currently available through "
            "the student account portal.",
        )
        return _dashboard_redirect(user)

    if not user.phone_number:
        messages.error(
            request,
            "Add a phone number to your account before verifying it.",
        )
        return redirect("student_dashboard")

    if user.phone_verified:
        messages.info(
            request,
            "Your phone number is already verified.",
        )
        return redirect("student_dashboard")

    throttle_key = f"phone-otp:{user.pk}"

    if cache.get(throttle_key):
        messages.error(
            request,
            "Please wait before requesting another verification code.",
        )
        return redirect("student_dashboard")

    cache.set(throttle_key, True, timeout=60)

    try:
        create_phone_otp(user)

    except Exception:
        messages.error(
            request,
            "We could not send your verification code. "
            "Check your phone number or try again later.",
        )
        return redirect("student_dashboard")

    messages.success(
        request,
        "A verification code has been sent to your phone.",
    )

    return redirect("accounts:verify_phone")


@login_required
def verify_phone_page(request):
    user = request.user

    if user.role != User.Role.STUDENT:
        messages.error(
            request,
            "Phone verification is currently available through "
            "the student account portal.",
        )
        return _dashboard_redirect(user)

    if user.phone_verified:
        messages.info(
            request,
            "Your phone number is already verified.",
        )
        return redirect("student_dashboard")

    if request.method == "POST":
        otp = request.POST.get("otp", "").strip()

        if not OTP_PATTERN.fullmatch(otp):
            messages.error(
                request,
                "Enter the six-digit verification code.",
            )
            return render(
                request,
                "accounts/verify_phone.html",
            )

        success, message = verify_phone_otp(user, otp)

        if success:
            messages.success(request, message)
            return redirect("student_dashboard")

        messages.error(request, message)

    return render(
        request,
        "accounts/verify_phone.html",
    )


def user_logout(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("accounts:user_login")
