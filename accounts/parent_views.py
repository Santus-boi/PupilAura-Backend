
import re

from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render

from .models import (
    User,
    ParentProfile,
    ParentStudentLink,
)
from .services import send_verification_email


PHONE_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")


def _parent_dashboard_redirect():
    return redirect("accounts:parent_dashboard")


def parent_register(request):
    """
    Register a parent account.
    The parent role is assigned by the server, never by form input.
    """

    if request.user.is_authenticated:
        if request.user.role == User.Role.PARENT:
            if not request.user.email_verified:
                return redirect("accounts:verification_pending")

            return _parent_dashboard_redirect()

        messages.info(
            request,
            "Log out of your current account before registering as a parent.",
        )
        return redirect("accounts:user_login")

    if request.method != "POST":
        return render(
            request,
            "accounts/parent_register.html",
        )

    first_name = request.POST.get("first_name", "").strip()
    last_name = request.POST.get("last_name", "").strip()
    email = request.POST.get("email", "").strip().lower()
    phone_number = request.POST.get("phone_number", "").strip()
    occupation = request.POST.get("occupation", "").strip()
    address = request.POST.get("address", "").strip()
    password = request.POST.get("password", "")
    confirm_password = request.POST.get("confirm_password", "")

    if not first_name or not last_name or not email or not password:
        messages.error(
            request,
            "First name, last name, email and password are required.",
        )
        return render(request, "accounts/parent_register.html")

    if phone_number and not PHONE_PATTERN.fullmatch(phone_number):
        messages.error(
            request,
            "Enter your phone number in international format, "
            "for example +2348012345678.",
        )
        return render(request, "accounts/parent_register.html")

    if password != confirm_password:
        messages.error(request, "Passwords do not match.")
        return render(request, "accounts/parent_register.html")

    if User.objects.filter(email__iexact=email).exists():
        messages.error(
            request,
            "An account with this email already exists.",
        )
        return render(request, "accounts/parent_register.html")

    if phone_number and User.objects.filter(
        phone_number=phone_number
    ).exists():
        messages.error(
            request,
            "This phone number is already attached to an account.",
        )
        return render(request, "accounts/parent_register.html")

    try:
        validate_password(password)
    except ValidationError as error:
        for message in error.messages:
            messages.error(request, message)

        return render(request, "accounts/parent_register.html")

    try:
        with transaction.atomic():
            user = User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number or None,
                role=User.Role.PARENT,
                email_verified=False,
                phone_verified=False,
            )

            ParentProfile.objects.create(
                user=user,
                occupation=occupation,
                address=address,
            )

    except IntegrityError:
        messages.error(
            request,
            "An account already exists with one of those details.",
        )
        return render(request, "accounts/parent_register.html")

    try:
        send_verification_email(user, request)

    except Exception:
        messages.warning(
            request,
            "Your parent account was created, but the verification "
            "email could not be sent. Please sign in to request another.",
        )

    else:
        messages.success(
            request,
            "Parent account created. Check your email to complete verification.",
        )

    return redirect("accounts:parent_login")


def parent_login(request):
    """
    Parent-only authentication.
    Student and admin accounts cannot use this endpoint.
    """

    if request.user.is_authenticated:
        if request.user.role == User.Role.PARENT:
            if not request.user.email_verified:
                return redirect("accounts:verification_pending")

            return _parent_dashboard_redirect()

        messages.info(
            request,
            "This sign-in page is for parent accounts only.",
        )
        return redirect("accounts:user_login")

    if request.method != "POST":
        return render(
            request,
            "accounts/parent_login.html",
        )

    identifier = request.POST.get(
        "login_identifier",
        "",
    ).strip()

    password = request.POST.get("password", "")

    if not identifier or not password:
        messages.error(
            request,
            "Enter your email or username and password.",
        )
        return render(request, "accounts/parent_login.html")

    user = authenticate(
        request,
        login_identifier=identifier,
        password=password,
    )

    if user is None:
        messages.error(
            request,
            "Invalid login details. Check your credentials and try again.",
        )
        return render(request, "accounts/parent_login.html")

    if user.role != User.Role.PARENT:
        messages.error(
            request,
            "This sign-in page is for parent accounts only.",
        )
        return render(request, "accounts/parent_login.html")

    login(request, user)

    if not user.email_verified:
        messages.info(
            request,
            "Verify your email address before accessing the Parent Portal.",
        )
        return redirect("accounts:verification_pending")

    return _parent_dashboard_redirect()


@login_required
def parent_dashboard(request):
    """
    Display only children whose parent relationship is approved.
    """

    user = request.user

    if user.role != User.Role.PARENT:
        messages.error(
            request,
            "You do not have permission to access the Parent Portal.",
        )

        if user.role == User.Role.ADMIN:
            return redirect("/admin-dashboard/")

        return redirect("student_dashboard")

    if not user.email_verified:
        return redirect("accounts:verification_pending")

    parent_profile, _ = ParentProfile.objects.get_or_create(
        user=user
    )

    approved_links = (
        ParentStudentLink.objects.filter(
            parent=user,
            status=ParentStudentLink.Status.APPROVED,
            student__role=User.Role.STUDENT,
        )
        .select_related(
            "student",
            "student__student_profile",
        )
        .order_by("-approved_at", "-created_at")
    )

    pending_count = ParentStudentLink.objects.filter(
        parent=user,
        status=ParentStudentLink.Status.PENDING,
    ).count()

    context = {
        "parent": user,
        "parent_profile": parent_profile,
        "children": approved_links,
        "children_count": approved_links.count(),
        "pending_count": pending_count,
    }

    return render(
        request,
        "parents/dashboard.html",
        context,
    )
