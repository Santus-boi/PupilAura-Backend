
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User
from learning.models import (
    EducationLevel,
    Subject,
    Term,
    Week,
    Lesson as CurriculumLesson,
)

from .models import (
    NurseryGame,
    NurseryLesson,
    NurseryProgress,
    NurseryStory,
)


def _get_nursery_student_class(request):
    """Return the student's assigned Nursery class."""

    if not request.user.is_authenticated:
        return None

    if request.user.role != User.Role.STUDENT:
        return None

    profile = getattr(
        request.user,
        "student_profile",
        None,
    )

    if profile is None or profile.curriculum_level is None:
        return None

    if (
        profile.curriculum_level.level_type
        != EducationLevel.LevelType.NURSERY
    ):
        return None

    school_class = profile.school_class

    if (
        school_class is None
        or school_class.education_level.level_type
        != EducationLevel.LevelType.NURSERY
    ):
        return None

    return school_class


@login_required
def dashboard(request):

    if request.user.role != User.Role.STUDENT:
        return redirect("accounts:user_login")

    profile = getattr(
        request.user,
        "student_profile",
        None,
    )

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

    # Start with empty querysets.
    lessons = CurriculumLesson.objects.none()
    stories = NurseryStory.objects.none()
    games = NurseryGame.objects.none()
    subjects = Subject.objects.none()

    if school_class:

        # NEW: Load lessons from the shared curriculum system.
        lessons = CurriculumLesson.objects.filter(
            week__term__subject__school_class=school_class,
            published=True,
        ).select_related(
            "week",
            "week__term",
            "week__term__subject",
        ).order_by(
            "week__term__order",
            "week__term__subject__name",
            "week__number",
            "order",
        )

        # Existing Nursery stories.
        stories = NurseryStory.objects.filter(
            school_classes=school_class,
            published=True,
        )

        # Existing Nursery games.
        games = NurseryGame.objects.filter(
            school_classes=school_class,
            published=True,
        )

        # Shared curriculum subjects.
        subjects = Subject.objects.filter(
            school_class=school_class,
        ).prefetch_related(
            "terms",
        )

    # Existing Nursery progress records.
    progress = NurseryProgress.objects.filter(
        user=request.user,
    )

    context = {
        "profile": profile,
        "school_class": school_class,

        "lessons": lessons,
        "stories": stories,
        "games": games,
        "subjects": subjects,

        # Count actual published curriculum lessons.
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


@login_required
def curriculum_subject(request, subject_id):

    school_class = _get_nursery_student_class(request)

    if school_class is None:
        return redirect("nursery:dashboard")

    subject = get_object_or_404(
        Subject,
        pk=subject_id,
        school_class=school_class,
    )

    return render(
        request,
        "nursery/curriculum_page.html",
        {
            "page_type": "subject",
            "school_class": school_class,
            "subject": subject,
            "terms": subject.terms.all(),
        },
    )


@login_required
def curriculum_term(request, subject_id, term_id):

    school_class = _get_nursery_student_class(request)

    if school_class is None:
        return redirect("nursery:dashboard")

    subject = get_object_or_404(
        Subject,
        pk=subject_id,
        school_class=school_class,
    )

    term = get_object_or_404(
        Term,
        pk=term_id,
        subject=subject,
    )

    return render(
        request,
        "nursery/curriculum_page.html",
        {
            "page_type": "term",
            "school_class": school_class,
            "subject": subject,
            "term": term,
            "weeks": term.weeks.all(),
        },
    )


@login_required
def curriculum_week(
    request,
    subject_id,
    term_id,
    week_id,
):

    school_class = _get_nursery_student_class(request)

    if school_class is None:
        return redirect("nursery:dashboard")

    subject = get_object_or_404(
        Subject,
        pk=subject_id,
        school_class=school_class,
    )

    term = get_object_or_404(
        Term,
        pk=term_id,
        subject=subject,
    )

    week = get_object_or_404(
        Week,
        pk=week_id,
        term=term,
    )

    lessons = week.lessons.filter(
        published=True,
    )

    return render(
        request,
        "nursery/curriculum_page.html",
        {
            "page_type": "week",
            "school_class": school_class,
            "subject": subject,
            "term": term,
            "week": week,
            "lessons": lessons,
            "material": getattr(
                week,
                "curriculum_material",
                None,
            ),
        },
    )
