
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from accounts.models import User
from learning.models import EducationLevel


@login_required
def student_portal(request):
    """Central entry point for the PupilAura student workspace."""

    if request.user.role != User.Role.STUDENT:
        return redirect("accounts:user_login")

    profile = getattr(request.user, "student_profile", None)

    if profile is None:
        return redirect("student_profile")

    is_nursery = (
        profile.curriculum_level is not None
        and profile.curriculum_level.level_type
        == EducationLevel.LevelType.NURSERY
    )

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
        },
    )


@login_required
def nursery_world(request):
    """Redirect nursery learners to the independent Nursery application."""

    if request.user.role != User.Role.STUDENT:
        return redirect("accounts:user_login")

    profile = getattr(request.user, "student_profile", None)

    if (
        profile is None
        or profile.curriculum_level is None
        or profile.curriculum_level.level_type
        != EducationLevel.LevelType.NURSERY
    ):
        return redirect("student_portal")

    return redirect("nursery:dashboard")
