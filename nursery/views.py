
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from accounts.models import User
from learning.models import EducationLevel

from .models import (
    NurseryGame,
    NurseryLesson,
    NurseryProgress,
    NurseryStory,
)


@login_required
def dashboard(request):
    if request.user.role != User.Role.STUDENT:
        return redirect("accounts:user_login")

    profile = getattr(request.user, "student_profile", None)

    if profile is None:
        return redirect("student_profile")

    if (
        profile.curriculum_level is None
        or profile.curriculum_level.level_type
        != EducationLevel.LevelType.NURSERY
    ):
        return redirect("student_portal")

    school_class = profile.school_class

    if (
        school_class is None
        or school_class.education_level.level_type
        != EducationLevel.LevelType.NURSERY
    ):
        school_class = None

    lessons = NurseryLesson.objects.none()
    stories = NurseryStory.objects.none()
    games = NurseryGame.objects.none()

    if school_class:
        lessons = NurseryLesson.objects.filter(
            school_class=school_class,
            published=True,
        )

        stories = NurseryStory.objects.filter(
            school_classes=school_class,
            published=True,
        )

        games = NurseryGame.objects.filter(
            school_classes=school_class,
            published=True,
        )

    progress = NurseryProgress.objects.filter(
        user=request.user,
    )

    context = {
        "profile": profile,
        "school_class": school_class,
        "lessons": lessons,
        "stories": stories,
        "games": games,
        "lesson_count": lessons.count(),
        "story_count": stories.count(),
        "game_count": games.count(),
        "completed_count": progress.filter(
            completed=True,
        ).count(),
        "recent_progress": progress.select_related(
            "lesson",
            "story",
            "game",
        )[:5],
    }

    return render(
        request,
        "nursery/dashboard.html",
        context,
    )
