from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from accounts.models import User
from nursery.models import NurseryEnrollment


@login_required
def student_portal(request):
    """Central entry point for the PupilAura student workspace."""

    if request.user.role != User.Role.STUDENT:
        return redirect("accounts:user_login")

    profile = getattr(request.user, "student_profile", None)

    if profile is None:
        return redirect("student_profile")

    nursery_enrollment = (
        NurseryEnrollment.objects
        .select_related("nursery_class")
        .filter(
            user=request.user,
            is_active=True,
            nursery_class__is_active=True,
        )
        .first()
    )

    is_nursery = nursery_enrollment is not None

    if is_nursery:
        workspaces = [
            {
                "name": "Nursery World",
                "description": (
                    "Explore nursery lessons, stories, "
                    "activities and educational games."
                ),
                "icon": "bi-balloon-heart-fill",
                "url": "nursery_world",
                "theme": "nursery",
            }
        ]
    else:
        workspaces = [
            {
                "name": "School Curriculum",
                "description": "Access your classes, subjects and lessons.",
                "icon": "bi-mortarboard-fill",
                "url": "student_classes",
                "theme": "school",
            },
            {
                "name": "Technology Academy",
                "description": "Learn programming and digital skills.",
                "icon": "bi-code-slash",
                "url": "tech:tech_home",
                "theme": "technology",
            },
            {
                "name": "Exam Preparation",
                "description": "Prepare for WAEC, NECO and JAMB.",
                "icon": "bi-journal-check",
                "url": "exam_prep:home",
                "theme": "exams",
            },
            {
                "name": "Community",
                "description": "Connect and learn with other students.",
                "icon": "bi-people-fill",
                "url": "community:home",
                "theme": "community",
            },
        ]

    return render(
        request,
        "student/portal.html",
        {
            "profile": profile,
            "workspaces": workspaces,
            "is_nursery": is_nursery,
            "nursery_enrollment": nursery_enrollment,
        },
    )


@login_required
def nursery_world(request):
    """Redirect enrolled Nursery learners to the independent Nursery app."""

    if request.user.role != User.Role.STUDENT:
        return redirect("accounts:user_login")

    enrollment = (
        NurseryEnrollment.objects
        .filter(
            user=request.user,
            is_active=True,
            nursery_class__is_active=True,
        )
        .first()
    )

    if enrollment is None:
        return redirect("student_portal")

    return redirect("nursery:dashboard")