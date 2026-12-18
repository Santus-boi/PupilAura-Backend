
import hashlib
import secrets
import re
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from .models import (
    User,
    ParentProfile,
    ParentStudentLink,
    StudentParentInvitation,
)
from .services import send_verification_email


PHONE_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")

AUTH_BACKEND = "accounts.backends.EmailUsernamePhoneBackend"


def _parent_dashboard_redirect():
    return redirect("accounts:parent_dashboard")


def _sign_in_user(request, user):
    """Create an authenticated session for the parent."""

    login(
        request,
        user,
        backend=AUTH_BACKEND,
    )


def parent_register(request):
    """Register a parent and automatically sign them in."""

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
        return render(request, "accounts/parent_register.html")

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

    # Sign in immediately, but keep the account restricted
    # until its email address has been verified.
    _sign_in_user(request, user)

    try:
        send_verification_email(user, request)

    except Exception:
        messages.warning(
            request,
            "Your parent account has been created, but we could not "
            "send the verification email. You can request another below.",
        )

    return redirect("accounts:verification_pending")


def parent_login(request):
    """Parent-only authentication."""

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
        return render(request, "accounts/parent_login.html")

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

    if user is None or user.role != User.Role.PARENT:
        messages.error(
            request,
            "Invalid parent login details. Check your credentials and try again.",
        )
        return render(request, "accounts/parent_login.html")

    login(request, user)

    if not user.email_verified:
        return redirect("accounts:verification_pending")

    return _parent_dashboard_redirect()


@login_required
def parent_dashboard(request):
    """Display only children whose parent relationship is approved."""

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


@login_required
def create_parent_invitation(request):
    """
    Let a student voluntarily generate a one-time parent invitation.
    The plain code is displayed only once and is never stored.
    """

    user = request.user

    if user.role != User.Role.STUDENT:
        messages.error(
            request,
            "Only student accounts can create parent invitations.",
        )
        return redirect("student_dashboard")

    if not user.email_verified:
        return redirect("accounts:verification_pending")

    if request.method == "POST":
        invitation_code = secrets.token_urlsafe(18)

        code_hash = hashlib.sha256(
            invitation_code.encode("utf-8")
        ).hexdigest()

        StudentParentInvitation.objects.create(
            student=user,
            code_hash=code_hash,
            expires_at=timezone.now() + timedelta(hours=48),
        )

        return render(
            request,
            "parents/create_invitation.html",
            {
                "invitation_code": invitation_code,
                "expires_in_hours": 48,
            },
        )

    return render(
        request,
        "parents/create_invitation.html",
        {
            "invitation_code": None,
        },
    )


@login_required
def redeem_parent_invitation(request):
    """
    Allow a verified parent to submit a student's invitation code.
    The resulting relationship remains pending for admin approval.
    """

    user = request.user

    if user.role != User.Role.PARENT:
        messages.error(
            request,
            "Only parent accounts can submit an invitation code.",
        )
        return redirect("student_dashboard")

    if not user.email_verified:
        return redirect("accounts:verification_pending")

    if request.method != "POST":
        return render(
            request,
            "parents/redeem_invitation.html",
        )

    submitted_code = request.POST.get(
        "invitation_code",
        "",
    ).strip()

    if not submitted_code:
        messages.error(request, "Enter an invitation code.")

        return render(
            request,
            "parents/redeem_invitation.html",
        )

    code_hash = hashlib.sha256(
        submitted_code.encode("utf-8")
    ).hexdigest()

    try:
        with transaction.atomic():
            invitation = (
                StudentParentInvitation.objects
                .select_for_update()
                .select_related("student")
                .get(code_hash=code_hash)
            )

            if not invitation.is_valid:
                messages.error(
                    request,
                    "This invitation code has expired or has already been used.",
                )
                return render(
                    request,
                    "parents/redeem_invitation.html",
                )

            student = invitation.student

            if student.role != User.Role.STUDENT:
                messages.error(
                    request,
                    "This invitation is not linked to a valid student account.",
                )
                return render(
                    request,
                    "parents/redeem_invitation.html",
                )

            existing_link = (
                ParentStudentLink.objects
                .select_for_update()
                .filter(
                    parent=user,
                    student=student,
                )
                .first()
            )

            if existing_link:
                if existing_link.status == ParentStudentLink.Status.APPROVED:
                    messages.info(
                        request,
                        "Your account is already connected to this student.",
                    )
                    return redirect("accounts:parent_dashboard")

                if existing_link.status == ParentStudentLink.Status.PENDING:
                    messages.info(
                        request,
                        "Your connection request is already awaiting admin approval.",
                    )
                    return redirect("accounts:parent_dashboard")

                existing_link.status = ParentStudentLink.Status.PENDING
                existing_link.approved_by = None
                existing_link.approved_at = None

                existing_link.save(
                    update_fields=[
                        "status",
                        "approved_by",
                        "approved_at",
                        "updated_at",
                    ]
                )

            else:
                ParentStudentLink.objects.create(
                    parent=user,
                    student=student,
                    status=ParentStudentLink.Status.PENDING,
                )

            invitation.used_at = timezone.now()
            invitation.save(update_fields=["used_at"])

    except StudentParentInvitation.DoesNotExist:
        messages.error(
            request,
            "The invitation code is invalid. Check it and try again.",
        )
        return render(
            request,
            "parents/redeem_invitation.html",
        )

    except IntegrityError:
        messages.error(
            request,
            "The request could not be completed. Please try again.",
        )
        return render(
            request,
            "parents/redeem_invitation.html",
        )

    messages.success(
        request,
        "Your connection request has been submitted. "
        "An administrator must approve it before you can view student information.",
    )

    return redirect("accounts:parent_dashboard")
