
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from accounts.models import User

from .models import (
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
    """Return the student's active independent Nursery enrollment."""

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


def _get_class_stories(nursery_class):
    """Return published stories assigned to this class or shared globally."""

    if nursery_class is None:
        return NurseryStory.objects.none()

    return (
        NurseryStory.objects
        .filter(published=True)
        .filter(
            Q(nursery_classes=nursery_class)
            | Q(nursery_classes__isnull=True)
        )
        .distinct()
        .order_by("order", "title")
    )


def _get_class_games(nursery_class):
    """Return published age-appropriate games for this class."""

    if nursery_class is None:
        return NurseryGame.objects.none()

    return (
        NurseryGame.objects
        .filter(
            published=True,
            min_age__lte=nursery_class.min_age,
            max_age__gte=nursery_class.max_age,
        )
        .filter(
            Q(nursery_classes=nursery_class)
            | Q(nursery_classes__isnull=True)
        )
        .distinct()
        .order_by("order", "title")
    )


def _student_nursery_or_redirect(request):
    """Require a student with an active Nursery enrollment."""

    if request.user.role != User.Role.STUDENT:
        return None, redirect("accounts:user_login")

    enrollment = _get_nursery_enrollment(request)

    if enrollment is None:
        return None, redirect("nursery:dashboard")

    return enrollment, None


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

    stories = _get_class_stories(nursery_class)
    games = _get_class_games(nursery_class)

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
def story_detail(request, story_id):

    enrollment, response = _student_nursery_or_redirect(request)

    if response:
        return response

    story = get_object_or_404(
        _get_class_stories(enrollment.nursery_class),
        pk=story_id,
    )

    progress, created = NurseryProgress.objects.get_or_create(
        user=request.user,
        story=story,
    )

    if request.method == "POST":
        progress.completed = True
        progress.completed_at = timezone.now()
        progress.save(
            update_fields=[
                "completed",
                "completed_at",
                "updated_at",
            ]
        )

        return redirect(
            "nursery:story_detail",
            story_id=story.id,
        )

    return render(
        request,
        "nursery/story_detail.html",
        {
            "nursery_class": enrollment.nursery_class,
            "story": story,
            "progress": progress,
        },
    )


@login_required
def game_detail(request, game_id):

    enrollment, response = _student_nursery_or_redirect(request)

    if response:
        return response

    game = get_object_or_404(
        _get_class_games(enrollment.nursery_class),
        pk=game_id,
    )

    progress, created = NurseryProgress.objects.get_or_create(
        user=request.user,
        game=game,
    )

    if request.method == "POST":

        try:
            score = int(request.POST.get("score", 0))
            time_spent = int(
                request.POST.get("time_spent_seconds", 0)
            )
        except (TypeError, ValueError):
            score = 0
            time_spent = 0

        score = max(0, min(score, 1000))
        time_spent = max(0, min(time_spent, 86400))

        progress.score = score
        progress.time_spent_seconds = time_spent
        progress.completed = True
        progress.completed_at = timezone.now()

        progress.save(
            update_fields=[
                "score",
                "time_spent_seconds",
                "completed",
                "completed_at",
                "updated_at",
            ]
        )

        return redirect(
            "nursery:game_detail",
            game_id=game.id,
        )

    return render(
        request,
        "nursery/game_detail.html",
        {
            "nursery_class": enrollment.nursery_class,
            "game": game,
            "progress": progress,
        },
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
            "material": None,
        },
    )



@login_required
def curriculum_lesson(
    request,
    subject_id,
    term_id,
    week_id,
    lesson_id,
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

    lesson = get_object_or_404(
        NurseryCurriculumLesson,
        pk=lesson_id,
        nursery_week=week,
        published=True,
    )

    return render(
        request,
        "nursery/lesson_detail.html",
        {
            "school_class": nursery_class,
            "nursery_class": nursery_class,
            "subject": subject,
            "term": term,
            "week": week,
            "lesson": lesson,
            "next_lesson": (
                week.lessons.filter(
                    published=True,
                    order__gt=lesson.order,
                ).order_by("order", "title").first()
            ),
        },
    )
