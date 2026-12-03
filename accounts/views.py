
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import redirect, render

from .models import User, StudentProfile


# ==============================================================
# REGISTER
# ==============================================================

def register(request):

    if request.user.is_authenticated:
        if request.user.role == User.Role.ADMIN:
            return redirect("/admin-dashboard/")
        if request.user.role == User.Role.PARENT:
            return redirect("/parent/dashboard/")
        return redirect("/student/dashboard/")

    if request.method == "POST":

        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not email:
            messages.error(request, "Email is required.")
            return render(request, "accounts/register.html")

        if not password:
            messages.error(request, "Password is required.")
            return render(request, "accounts/register.html")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "accounts/register.html")

        if User.objects.filter(email__iexact=email).exists():
            messages.error(
                request,
                "An account with this email already exists."
            )
            return render(request, "accounts/register.html")

        try:
            validate_password(password)
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
            return render(request, "accounts/register.html")

        user = User.objects.create_user(
            email=email,
            password=password,
            role=User.Role.STUDENT,
        )

        StudentProfile.objects.create(user=user)

        login(request, user)

        messages.success(
            request,
            f"Welcome to PupilAura, {user.username}!"
        )

        return redirect("/student/dashboard/")

    return render(request, "accounts/register.html")


# ==============================================================
# LOGIN — USERNAME OR EMAIL
# ==============================================================

def user_login(request):

    if request.user.is_authenticated:
        if request.user.role == User.Role.ADMIN:
            return redirect("/admin-dashboard/")
        if request.user.role == User.Role.PARENT:
            return redirect("/parent/dashboard/")
        return redirect("/student/dashboard/")

    if request.method == "POST":

        identifier = request.POST.get(
            "login_identifier", ""
        ).strip()

        password = request.POST.get("password", "")

        if not identifier or not password:
            messages.error(
                request,
                "Enter your username or email and password."
            )
            return render(request, "accounts/login.html")

        user_record = None

        if "@" in identifier:
            user_record = User.objects.filter(
                email__iexact=identifier
            ).first()
        else:
            user_record = User.objects.filter(
                username__iexact=identifier
            ).first()

        user = None

        if user_record:
            user = authenticate(
                request,
                email=user_record.email,
                password=password,
            )

        if user is not None:

            if user.role == User.Role.PARENT:
                messages.info(
                    request,
                    "The Parent Portal is being prepared. Please check back soon."
                )
                return render(request, "accounts/login.html")

            login(request, user)

            if user.role == User.Role.ADMIN:
                return redirect("/admin-dashboard/")

            return redirect("/student/dashboard/")

        messages.error(
            request,
            "Invalid username/email or password."
        )

    return render(request, "accounts/login.html")


# ==============================================================
# LOGOUT
# ==============================================================

def user_logout(request):

    logout(request)

    return redirect("accounts:user_login")
