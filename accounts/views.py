
import re

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .models import User, StudentProfile, ParentProfile
from .services import (
    create_phone_otp,
    send_verification_email,
    verify_email_token,
    verify_phone_otp,
)


USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")
PHONE_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")
OTP_PATTERN = re.compile(r"^\d{6}$")

AUTH_BACKEND = "accounts.backends.EmailUsernamePhoneBackend"


def _dashboard_redirect(user):
    """Redirect users to the dashboard appropriate to their role."""

    if user.role == User.Role.ADMIN:
        return redirect("/admin-dashboard/")

    if user.role == User.Role.PARENT:
        return redirect("accounts:parent_dashboard")

    return redirect("student_dashboard")


def _sign_in_user(request, user):
    """Authenticate a newly created or verified user into the session."""

    login(
        request,
        user,
        backend=AUTH_BACKEND,
    )


def _render_login(request):
    return render(request, "accounts/login.html")


def _render_register(request):
    return render(request, "accounts/register.html")


def register(request):
    """
    Unified public registration for students and parents.
    """

    if request.user.is_authenticated:
        if not request.user.email_verified:
            return redirect("accounts:verification_pending")

        return _dashboard_redirect(request.user)

    if request.method != "POST":
        return _render_register(request)

    account_type = request.POST.get(
        "account_type",
        "student",
    ).strip().lower()

    if account_type not in ("student", "parent"):
        messages.error(request, "Please select a valid account type.")
        return _render_register(request)

    username = request.POST.get("username", "").strip()
    first_name = request.POST.get("first_name", "").strip()
    last_name = request.POST.get("last_name", "").strip()
    email = request.POST.get("email", "").strip().lower()
    phone_number = request.POST.get("phone_number", "").strip()
    occupation = request.POST.get("occupation", "").strip()
    address = request.POST.get("address", "").strip()
    password = request.POST.get("password", "")
    confirm_password = request.POST.get("confirm_password", "")

    if not email or not password:
        messages.error(request, "Email and password are required.")
        return _render_register(request)

    if account_type == "student" and not username:
        messages.error(
            request,
            "Username is required for student accounts.",
        )
        return _render_register(request)

    if account_type == "parent" and (
        not first_name or not last_name
    ):
        messages.error(
            request,
            "First name and last name are required for parent accounts.",
        )
        return _render_register(request)

    if username and not USERNAME_PATTERN.fullmatch(username):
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

    if username and User.objects.filter(
        username__iexact=username
    ).exists():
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

    role = (
        User.Role.PARENT
        if account_type == "parent"
        else User.Role.STUDENT
    )

    try:
        with transaction.atomic():
            user_data = {
                "email": email,
                "password": password,
                "phone_number": phone_number or None,
                "role": role,
                "email_verified": False,
                "phone_verified": False,
            }

            if username:
                user_data["username"] = username

            if account_type == "parent":
                user_data["first_name"] = first_name
                user_data["last_name"] = last_name

            user = User.objects.create_user(**user_data)

            if account_type == "parent":
                ParentProfile.objects.create(
                    user=user,
                    occupation=occupation,
                    address=address,
                )
            else:
                StudentProfile.objects.create(user=user)

    except IntegrityError:
        messages.error(
            request,
            "An account already exists with one of those details.",
        )
        return _render_register(request)

    # Sign in immediately, but restrict access until verification.
    _sign_in_user(request, user)

    try:
        send_verification_email(user, request)

    except Exception:
        messages.warning(
            request,
            "Your account has been created, but we could not send "
            "the verification email. You can request another email below.",
        )

    return redirect("accounts:verification_pending")


def user_login(request):
    """Authenticate student, parent or administrator accounts."""

    if request.user.is_authenticated:
        if not request.user.email_verified:
            return redirect("accounts:verification_pending")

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
        messages.error(
            request,
            "Invalid login details, or your account is not active. "
            "Check your credentials and try again.",
        )
        return _render_login(request)

    login(request, user)

    if not user.email_verified:
        return redirect("accounts:verification_pending")

    return _dashboard_redirect(user)


@require_http_methods(["GET", "POST"])
def verify_email(request, token):
    """
    GET displays a confirmation page without consuming the token.

    POST validates the token, verifies the email and automatically
    signs the user in.
    """

    if request.method == "GET":
        return render(
            request,
            "accounts/verify_email_confirm.html",
            {"token": token},
        )

    user, status = verify_email_token(token)

    if status == "expired":
        messages.error(
            request,
            "That verification link has expired. Request a new one.",
        )
        return redirect("accounts:user_login")

    if status != "success":
        messages.error(
            request,
            "That verification link is invalid or has already been used.",
        )
        return redirect("accounts:user_login")

    # Automatically sign in after successful email verification.
    _sign_in_user(request, user)

    return _dashboard_redirect(user)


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
        messages.info(request, "Your phone number is already verified.")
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
        messages.info(request, "Your phone number is already verified.")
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
    return redirect("accounts:user_login")
