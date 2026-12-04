
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from accounts.models import User

from .models import (
    NurseryClass,
    NurseryEnrollment,
    NurserySubject,
    NurseryTerm,
    NurseryWeek,
    NurseryCurriculumLesson,
    NurseryGame,
    NurseryProgress,
    NurseryStory,
)


def _get_nursery_enrollment(request):
    """
    Return the authenticated student's active Nursery enrollment.
    Nursery class assignment is independent of the shared school
    curriculum and StudentProfile class fields.
    """

    if not request.user.is_authenticated:
        return None

    if request.user.role != User.Role.STUDENT:
        return None

    return (
        NurseryEnrollment.objects
        .select_related("nursery_class")
        .filter(
            user=request.user,
            is_active=True,
            nursery_class__is_active=True,
        )
        .first()
    )


@login_required
def dashboard(request):

    if request.user.role != User.Role.STUDENT:
        return redirect("accounts:user_login")

    enrollment = _get_nursery_enrollment(request)

    nursery_class = (
        enrollment.nursery_class
        if enrollment
        else None
    )

    # Empty querysets prevent unrelated classes from appearing
    # when the student has not yet been enrolled.
    subjects = NurserySubject.objects.none()
    lessons = NurseryCurriculumLesson.objects.none()

    if nursery_class:

        subjects = (
            NurserySubject.objects
            .filter(
                nursery_class=nursery_class,
                is_active=True,
            )
            .prefetch_related("terms")
            .order_by("order", "name")
        )

        lessons = (
            NurseryCurriculumLesson.objects
            .filter(
                nursery_week__nursery_term__nursery_subject__nursery_class=nursery_class,
                nursery_week__nursery_term__nursery_subject__is_active=True,
                published=True,
            )
            .select_related(
                "nursery_week",
                "nursery_week__nursery_term",
                "nursery_week__nursery_term__nursery_subject",
            )
            .order_by(
                "nursery_week__nursery_term__order",
                "nursery_week__nursery_term__nursery_subject__order",
                "nursery_week__number",
                "order",
            )
        )

    # Legacy stories and games remain available while their
    # class assignments are being moved to independent Nursery classes.
    stories = NurseryStory.objects.filter(
        published=True,
    ).order_by("order", "title")

    games = NurseryGame.objects.filter(
        published=True,
    ).order_by("order", "title")

    # Preserve existing progress records for legacy lessons,
    # stories and games.
    progress = NurseryProgress.objects.filter(
        user=request.user,
    )

    context = {
        "profile": getattr(request.user, "student_profile", None),
        "enrollment": enrollment,
        "school_class": nursery_class,
        "nursery_class": nursery_class,

        "lessons": lessons,
        "stories": stories,
        "games": games,
        "subjects": subjects,

        "lesson_count": lessons.count(),
        "story_count": stories.count(),
        "game_count": games.count(),

        "completed_count": progress.filter(
            completed=True,
        ).count(),

        "recent_progress": (
            progress.select_related(
                "lesson",
                "story",
                "game",
            )[:5]
        ),
    }

    return render(
        request,
        "nursery/dashboard.html",
        context,
    )


@login_required
def curriculum_subject(request, subject_id):

    enrollment = _get_nursery_enrollment(request)

    if enrollment is None:
        return redirect("nursery:dashboard")

    nursery_class = enrollment.nursery_class

    subject = get_object_or_404(
        NurserySubject,
        pk=subject_id,
        nursery_class=nursery_class,
        is_active=True,
    )

    return render(
        request,
        "nursery/curriculum_page.html",
        {
            "page_type": "subject",
            "school_class": nursery_class,
            "nursery_class": nursery_class,
            "subject": subject,
            "terms": subject.terms.all(),
        },
    )


@login_required
def curriculum_term(request, subject_id, term_id):

    enrollment = _get_nursery_enrollment(request)

    if enrollment is None:
        return redirect("nursery:dashboard")

    nursery_class = enrollment.nursery_class

    subject = get_object_or_404(
        NurserySubject,
        pk=subject_id,
        nursery_class=nursery_class,
        is_active=True,
    )

    term = get_object_or_404(
        NurseryTerm,
        pk=term_id,
        nursery_subject=subject,
    )

    return render(
        request,
        "nursery/curriculum_page.html",
        {
            "page_type": "term",
            "school_class": nursery_class,
            "nursery_class": nursery_class,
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

    enrollment = _get_nursery_enrollment(request)

    if enrollment is None:
        return redirect("nursery:dashboard")

    nursery_class = enrollment.nursery_class

    subject = get_object_or_404(
        NurserySubject,
        pk=subject_id,
        nursery_class=nursery_class,
        is_active=True,
    )

    term = get_object_or_404(
        NurseryTerm,
        pk=term_id,
        nursery_subject=subject,
    )

    week = get_object_or_404(
        NurseryWeek,
        pk=week_id,
        nursery_term=term,
    )

    lessons = week.lessons.filter(
        published=True,
    ).order_by("order", "title")

    # Independent Nursery curriculum materials will be connected
    # separately. Do not query the shared school curriculum here.
    material = None

    return render(
        request,
        "nursery/curriculum_page.html",
        {
            "page_type": "week",
            "school_class": nursery_class,
            "nursery_class": nursery_class,
            "subject": subject,
            "term": term,
            "week": week,
            "lessons": lessons,
            "material": material,
        },
    )
