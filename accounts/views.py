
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


def _dashboard_redirect(user):
    if user.role == User.Role.ADMIN:
        return redirect("/admin-dashboard/")

    if user.role == User.Role.PARENT:
        # Do not send parents to a dashboard that may not exist yet.
        return redirect("accounts:user_login")

    return redirect("/student/dashboard/")


def register(request):
    if request.user.is_authenticated:
        return _dashboard_redirect(request.user)

    if request.method == "POST":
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
            return render(request, "accounts/register.html")

        if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username):
            messages.error(
                request,
                "Username must be 3–30 characters and contain only "
                "letters, numbers, dots, underscores or hyphens.",
            )
            return render(request, "accounts/register.html")

        if phone_number and not re.fullmatch(
            r"\+[1-9]\d{7,14}", phone_number
        ):
            messages.error(
                request,
                "Enter your phone number in international format, "
                "for example +2348012345678.",
            )
            return render(request, "accounts/register.html")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "accounts/register.html")

        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, "That email is already registered.")
            return render(request, "accounts/register.html")

        if User.objects.filter(username__iexact=username).exists():
            messages.error(request, "That username is already taken.")
            return render(request, "accounts/register.html")

        if phone_number and User.objects.filter(
            phone_number=phone_number
        ).exists():
            messages.error(
                request,
                "That phone number is already attached to an account.",
            )
            return render(request, "accounts/register.html")

        try:
            validate_password(password)
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
            return render(request, "accounts/register.html")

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
            return render(request, "accounts/register.html")

        try:
            send_verification_email(user, request)
        except Exception:
            # Keep the account so the user can request another email.
            messages.warning(
                request,
                "Your account was created, but the verification email "
                "could not be sent. Use Resend verification after "
                "email delivery is configured.",
            )
        else:
            messages.success(
                request,
                "Account created. Check your email and verify it "
                "before logging in.",
            )

        return redirect("accounts:user_login")

    return render(request, "accounts/register.html")


def user_login(request):
    if request.user.is_authenticated:
        return _dashboard_redirect(request.user)

    if request.method == "POST":
        identifier = request.POST.get(
            "login_identifier", ""
        ).strip()
        password = request.POST.get("password", "")

        if not identifier or not password:
            messages.error(
                request,
                "Enter your username, email or verified phone number "
                "and password.",
            )
            return render(request, "accounts/login.html")

        user = authenticate(
            request,
            login_identifier=identifier,
            password=password,
        )

        if user is None:
            possible_user = User.objects.filter(
                email__iexact=identifier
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
                    "verified.",
                )
            return render(request, "accounts/login.html")

        if user.role == User.Role.PARENT:
            messages.info(
                request,
                "Parent sign-in is not available until the Parent "
                "Portal is released.",
            )
            return render(request, "accounts/login.html")

        login(request, user)
        return _dashboard_redirect(user)

    return render(request, "accounts/login.html")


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
            "Your email is verified. You can now log in.",
        )

    return redirect("accounts:user_login")


@require_POST
def resend_verification(request):
    email = request.POST.get("email", "").strip().lower()

    if not email:
        messages.error(request, "Enter your account email address.")
        return redirect("accounts:user_login")

    # Generic response prevents account enumeration.
    messages.success(
        request,
        "If an unverified account exists for that email, "
        "a verification message will be sent.",
    )

    throttle_key = f"resend-verification:{email}"
    if cache.get(throttle_key):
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
            # Avoid revealing delivery/provider errors to anonymous users.
            pass

    return redirect("accounts:user_login")


@login_required
@require_POST
def send_phone_verification(request):
    user = request.user

    if not user.phone_number:
        messages.error(
            request,
            "Add a phone number to your account before verifying it.",
        )
        return redirect("student_dashboard")

    if user.phone_verified:
        messages.info(request, "Your phone number is already verified.")
        return redirect("student_dashboard")

    throttle_key = f"phone-otp:{user.pk}"
    if cache.get(throttle_key):
        messages.error(
            request,
            "Please wait before requesting another code.",
        )
        return redirect("student_dashboard")

    cache.set(throttle_key, True, timeout=60)

    try:
        create_phone_otp(user)
    except Exception:
        messages.error(
            request,
            "We could not send your verification code. "
            "Try again later.",
        )
        return redirect("student_dashboard")

    messages.success(
        request,
        "A verification code has been sent to your phone.",
    )
    return redirect("accounts:verify_phone")


@login_required
def verify_phone_page(request):
    if request.user.phone_verified:
        messages.info(request, "Your phone number is already verified.")
        return redirect("student_dashboard")

    if request.method == "POST":
        otp = request.POST.get("otp", "").strip()

        if not re.fullmatch(r"\d{6}", otp):
            messages.error(request, "Enter the six-digit code.")
            return render(request, "accounts/verify_phone.html")

        success, message = verify_phone_otp(request.user, otp)

        if success:
            messages.success(request, message)
            return redirect("student_dashboard")

        messages.error(request, message)

    return render(request, "accounts/verify_phone.html")


def user_logout(request):
    logout(request)
    return redirect("accounts:user_login")
