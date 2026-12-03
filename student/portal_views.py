
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from accounts.models import User
from learning.models import EducationLevel, SchoolClass
from play_learn.views import (
    get_available_play_games,
    prepare_play_games,
)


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
                "description": "Learn through stories, colours, sounds and games.",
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
    """Age-appropriate learning and games for nursery students."""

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

    school_class = profile.school_class

    class_name = (
        school_class.name.casefold()
        if school_class
        else ""
    )

    age_ranges = {
        "playgroup": (2, 3),
        "nursery 1": (3, 4),
        "nursery 2": (4, 5),
        "nursery 3": (5, 6),
    }

    minimum_age, maximum_age = age_ranges.get(
        class_name,
        (2, 6),
    )

    games = get_available_play_games()

    eligible_games = [
        game
        for game in games
        if (
            game.min_age <= maximum_age
            and game.max_age >= minimum_age
        )
    ]

    games = prepare_play_games(eligible_games)

    nursery_classes = SchoolClass.objects.filter(
        education_level__level_type=
        EducationLevel.LevelType.NURSERY
    ).order_by("order")

    return render(
        request,
        "play_learn/nursery_world.html",
        {
            "profile": profile,
            "school_class": school_class,
            "nursery_classes": nursery_classes,
            "games": games,
            "minimum_age": minimum_age,
            "maximum_age": maximum_age,
        },
    )
