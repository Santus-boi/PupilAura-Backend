from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from enrollments.models import ProgrammeEnrollment
from enrollments.services import request_enrollment

from .models import (
    NurseryClass,
    NurserySubject,
    NurseryTerm,
    NurseryWeek,
    NurseryCurriculumLesson,
    NurseryGame,
    NurseryProgress,
    NurseryStory,
)


# ============================================================
# CENTRAL NURSERY ENROLLMENT HELPERS
# ============================================================

def _get_enrolled_classes(user):
    """Return all currently accessible Nursery classes."""

    if not user or not user.is_authenticated:
        return NurseryClass.objects.none()

    now = timezone.now()

    class_ids = (
        ProgrammeEnrollment.objects
        .filter(
            student=user,
            programme_type="nursery_class",
            status=ProgrammeEnrollment.Status.ACTIVE,
        )
        .filter(
            Q(access_starts_at__isnull=True)
            | Q(access_starts_at__lte=now)
        )
        .filter(
            Q(access_expires_at__isnull=True)
            | Q(access_expires_at__gt=now)
        )
        .values_list("programme_id", flat=True)
    )

    return NurseryClass.objects.filter(
        id__in=class_ids,
        is_active=True,
    ).order_by("order", "name")


def _has_nursery_class_access(user, nursery_class):
    """Check access to one exact Nursery class."""

    if not user or not user.is_authenticated:
        return False

    if not nursery_class or not nursery_class.is_active:
        return False

    now = timezone.now()

    return ProgrammeEnrollment.objects.filter(
        student=user,
        programme_type="nursery_class",
        programme_id=nursery_class.id,
        status=ProgrammeEnrollment.Status.ACTIVE,
    ).filter(
        Q(access_starts_at__isnull=True)
        | Q(access_starts_at__lte=now)
    ).filter(
        Q(access_expires_at__isnull=True)
        | Q(access_expires_at__gt=now)
    ).exists()


def _get_selected_class(request, enrolled_classes):
    """Only allow selection of a class the learner has enrolled in."""

    selected_id = request.GET.get("class")

    if selected_id:
        try:
            selected_id = int(selected_id)
        except (TypeError, ValueError):
            selected_id = None

    if selected_id:
        selected_class = enrolled_classes.filter(
            id=selected_id
        ).first()

        if selected_class:
            return selected_class

    return enrolled_classes.first()


# ============================================================
# CLASS CATALOGUE AND ENROLLMENT
# ============================================================

def class_catalogue(request):
    """
    Public Nursery class catalogue.

    Visitors can browse active classes without enrolling.
    Logged-in users can see their existing enrollment status.
    """

    classes = NurseryClass.objects.filter(
        is_active=True,
    ).order_by("order", "name")

    enrolled_ids = set()

    if request.user.is_authenticated:
        enrolled_ids = set(
            _get_enrolled_classes(request.user)
            .values_list("id", flat=True)
        )

    return render(
        request,
        "nursery/class_catalogue.html",
        {
            "classes": classes,
            "enrolled_class_ids": enrolled_ids,
        },
    )


@login_required
def class_enroll(request, class_id):
    """
    GET  — show class details and enrollment confirmation.
    POST — create free enrollment or redirect to paid checkout.

    Paid access is never activated here.
    Payment verification activates it later.
    """

    nursery_class = get_object_or_404(
        NurseryClass,
        pk=class_id,
        is_active=True,
    )

    if _has_nursery_class_access(request.user, nursery_class):
        messages.info(
            request,
            "You are already enrolled in this Nursery class.",
        )
        return redirect("nursery:dashboard")

    if request.method == "POST":

        is_free = nursery_class.price <= 0

        try:
            enrollment = request_enrollment(
                request.user,
                "nursery_class",
                nursery_class.id,
                is_free=is_free,
                notes="Nursery class enrollment.",
            )

        except Exception:
            messages.error(
                request,
                "Your enrollment request could not be processed. "
                "Please try again.",
            )
            return redirect(
                "nursery:class_enroll",
                class_id=nursery_class.id,
            )

        if enrollment.is_active:
            messages.success(
                request,
                f"You have successfully enrolled in "
                f"{nursery_class.name}.",
            )
            return redirect("nursery:dashboard")

        return redirect(
            "payments:checkout",
            content_type="nursery_class",
            content_id=nursery_class.id,
        )

    return render(
        request,
        "nursery/class_enroll.html",
        {
            "nursery_class": nursery_class,
            "is_free": nursery_class.price <= 0,
        },
    )


# ============================================================
# STORIES AND GAMES
# ============================================================

def _get_class_stories(enrolled_classes):
    """Return global stories and stories assigned to enrolled classes."""

    class_ids = enrolled_classes.values_list("id", flat=True)

    return (
        NurseryStory.objects
        .filter(published=True)
        .filter(
            Q(nursery_classes__isnull=True)
            | Q(nursery_classes__id__in=class_ids)
        )
        .distinct()
        .order_by("order", "title")
    )


def _get_class_games(enrolled_classes):
    """Return global games and games assigned to enrolled classes."""

    class_ids = enrolled_classes.values_list("id", flat=True)

    return (
        NurseryGame.objects
        .filter(published=True)
        .filter(
            Q(nursery_classes__isnull=True)
            | Q(nursery_classes__id__in=class_ids)
        )
        .distinct()
        .order_by("order", "title")
    )


def _story_is_accessible(user, story):
    """Global stories are public to logged-in users."""

    assigned_class_ids = list(
        story.nursery_classes.values_list("id", flat=True)
    )

    if not assigned_class_ids:
        return True

    return _get_enrolled_classes(user).filter(
        id__in=assigned_class_ids
    ).exists()


def _game_is_accessible(user, game):
    """Global games are public to logged-in users."""

    assigned_class_ids = list(
        game.nursery_classes.values_list("id", flat=True)
    )

    if not assigned_class_ids:
        return True

    return _get_enrolled_classes(user).filter(
        id__in=assigned_class_ids
    ).exists()


# ============================================================
# NURSERY DASHBOARD
# ============================================================

@login_required
def dashboard(request):

    enrolled_classes = _get_enrolled_classes(request.user)

    nursery_class = _get_selected_class(
        request,
        enrolled_classes,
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

    stories = _get_class_stories(enrolled_classes)
    games = _get_class_games(enrolled_classes)

    progress = NurseryProgress.objects.filter(
        user=request.user,
    )

    context = {
        "profile": getattr(request.user, "student_profile", None),
        "enrollment": nursery_class,
        "school_class": nursery_class,
        "nursery_class": nursery_class,
        "enrolled_classes": enrolled_classes,
        "subjects": subjects,
        "lessons": lessons,
        "stories": stories,
        "games": games,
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


# ============================================================
# STORY DETAIL
# ============================================================

@login_required
def story_detail(request, story_id):

    story = get_object_or_404(
        NurseryStory.objects.filter(published=True),
        pk=story_id,
    )

    if not _story_is_accessible(request.user, story):
        return redirect("nursery:dashboard")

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
            "nursery_class": None,
            "story": story,
            "progress": progress,
        },
    )


# ============================================================
# GAME DETAIL
# ============================================================

@login_required
def game_detail(request, game_id):

    game = get_object_or_404(
        NurseryGame.objects.filter(published=True),
        pk=game_id,
    )

    if not _game_is_accessible(request.user, game):
        return redirect("nursery:dashboard")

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
            "nursery_class": None,
            "game": game,
            "progress": progress,
        },
    )


# ============================================================
# CURRICULUM ACCESS HELPER
# ============================================================

def _get_enrolled_subject(request, subject_id):

    subject = get_object_or_404(
        NurserySubject.objects.select_related("nursery_class"),
        pk=subject_id,
        is_active=True,
        nursery_class__is_active=True,
    )

    if not _has_nursery_class_access(
        request.user,
        subject.nursery_class,
    ):
        return None, redirect("nursery:dashboard")

    return subject, None


# ============================================================
# CURRICULUM SUBJECT
# ============================================================

@login_required
def curriculum_subject(request, subject_id):

    subject, response = _get_enrolled_subject(
        request,
        subject_id,
    )

    if response:
        return response

    nursery_class = subject.nursery_class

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


# ============================================================
# CURRICULUM TERM
# ============================================================

@login_required
def curriculum_term(request, subject_id, term_id):

    subject, response = _get_enrolled_subject(
        request,
        subject_id,
    )

    if response:
        return response

    nursery_class = subject.nursery_class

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


# ============================================================
# CURRICULUM WEEK
# ============================================================

@login_required
def curriculum_week(
    request,
    subject_id,
    term_id,
    week_id,
):

    subject, response = _get_enrolled_subject(
        request,
        subject_id,
    )

    if response:
        return response

    nursery_class = subject.nursery_class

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


# ============================================================
# CURRICULUM LESSON
# ============================================================

@login_required
def curriculum_lesson(
    request,
    subject_id,
    term_id,
    week_id,
    lesson_id,
):

    subject, response = _get_enrolled_subject(
        request,
        subject_id,
    )

    if response:
        return response

    nursery_class = subject.nursery_class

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

    next_lesson = (
        week.lessons.filter(
            published=True,
            order__gt=lesson.order,
        )
        .order_by("order", "title")
        .first()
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
            "next_lesson": next_lesson,
        },
    )