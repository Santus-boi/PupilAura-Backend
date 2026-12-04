from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from enrollments.models import ProgrammeEnrollment

from nursery.models import (
    NurseryClass,
    NurseryEnrollment,
    NurserySubject,
    NurseryTerm,
    NurseryWeek,
    NurseryCurriculumLesson,
    NurseryStory,
    NurseryGame,
    NurseryProgress,
)

from .admin_access import admin_required


# ============================================================
# NURSERY DASHBOARD OVERVIEW
# ============================================================

@admin_required
def nursery_overview(request):

    total_classes = NurseryClass.objects.count()
    active_classes = NurseryClass.objects.filter(
        is_active=True
    ).count()

    total_enrollments = ProgrammeEnrollment.objects.filter(
        programme_type="nursery_class"
    ).count()

    active_enrollments = ProgrammeEnrollment.objects.filter(
        programme_type="nursery_class",
        status=ProgrammeEnrollment.Status.ACTIVE,
    ).count()

    pending_enrollments = ProgrammeEnrollment.objects.filter(
        programme_type="nursery_class",
        status=ProgrammeEnrollment.Status.PENDING,
    ).count()

    total_subjects = NurserySubject.objects.count()
    total_lessons = NurseryCurriculumLesson.objects.count()
    published_lessons = NurseryCurriculumLesson.objects.filter(
        published=True
    ).count()

    total_stories = NurseryStory.objects.count()
    published_stories = NurseryStory.objects.filter(
        published=True
    ).count()

    total_games = NurseryGame.objects.count()
    published_games = NurseryGame.objects.filter(
        published=True
    ).count()

    total_progress = NurseryProgress.objects.count()
    completed_progress = NurseryProgress.objects.filter(
        completed=True
    ).count()

    recent_enrollments = (
        ProgrammeEnrollment.objects
        .filter(programme_type="nursery_class")
        .select_related("student")
        .order_by("-enrolled_at")[:8]
    )

    recent_progress = (
        NurseryProgress.objects
        .select_related("user", "story", "game")
        .order_by("-updated_at")[:8]
    )

    context = {
        "total_classes": total_classes,
        "active_classes": active_classes,
        "total_enrollments": total_enrollments,
        "active_enrollments": active_enrollments,
        "pending_enrollments": pending_enrollments,
        "total_subjects": total_subjects,
        "total_lessons": total_lessons,
        "published_lessons": published_lessons,
        "total_stories": total_stories,
        "published_stories": published_stories,
        "total_games": total_games,
        "published_games": published_games,
        "total_progress": total_progress,
        "completed_progress": completed_progress,
        "recent_enrollments": recent_enrollments,
        "recent_progress": recent_progress,
        "nav_active": "nursery",
    }

    return render(
        request,
        "admin_dashboard/nursery/overview.html",
        context,
    )


# ============================================================
# NURSERY CLASSES
# ============================================================

@admin_required
def nursery_classes(request):

    classes = NurseryClass.objects.all().order_by(
        "order",
        "name",
    )

    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    if search:
        classes = classes.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(class_type__icontains=search)
        )

    if status == "active":
        classes = classes.filter(is_active=True)

    elif status == "inactive":
        classes = classes.filter(is_active=False)

    context = {
        "classes": classes,
        "class_count": classes.count(),
        "active_count": NurseryClass.objects.filter(
            is_active=True
        ).count(),
        "inactive_count": NurseryClass.objects.filter(
            is_active=False
        ).count(),
        "search": search,
        "selected_status": status,
        "nav_active": "nursery_classes",
    }

    return render(
        request,
        "admin_dashboard/nursery/classes.html",
        context,
    )


# ============================================================
# NURSERY ENROLLMENTS
# ============================================================

@admin_required
def nursery_enrollments(request):

    enrollments = (
        ProgrammeEnrollment.objects
        .filter(programme_type="nursery_class")
        .select_related("student")
        .order_by("-enrolled_at")
    )

    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    valid_statuses = {
        choice[0]
        for choice in ProgrammeEnrollment.Status.choices
    }

    if status in valid_statuses:
        enrollments = enrollments.filter(status=status)
    else:
        status = ""

    if search:
        enrollments = enrollments.filter(
            Q(student__email__icontains=search)
            | Q(student__first_name__icontains=search)
            | Q(student__last_name__icontains=search)
        )

    class_ids = {
        enrollment.programme_id
        for enrollment in enrollments
    }

    classes = NurseryClass.objects.filter(
        id__in=class_ids
    )

    class_map = {
        nursery_class.id: nursery_class
        for nursery_class in classes
    }

    enrollment_list = []

    for enrollment in enrollments:
        enrollment.nursery_class = class_map.get(
            enrollment.programme_id
        )
        enrollment_list.append(enrollment)

    legacy_enrollments = (
        NurseryEnrollment.objects
        .select_related("user", "nursery_class")
        .order_by("-enrolled_at")
    )

    context = {
        "enrollments": enrollment_list,
        "enrollment_count": len(enrollment_list),
        "active_count": ProgrammeEnrollment.objects.filter(
            programme_type="nursery_class",
            status=ProgrammeEnrollment.Status.ACTIVE,
        ).count(),
        "pending_count": ProgrammeEnrollment.objects.filter(
            programme_type="nursery_class",
            status=ProgrammeEnrollment.Status.PENDING,
        ).count(),
        "legacy_enrollments": legacy_enrollments,
        "legacy_count": legacy_enrollments.count(),
        "search": search,
        "selected_status": status,
        "status_choices": ProgrammeEnrollment.Status.choices,
        "nav_active": "nursery_enrollments",
    }

    return render(
        request,
        "admin_dashboard/nursery/enrollments.html",
        context,
    )


# ============================================================
# NURSERY SUBJECTS
# ============================================================

@admin_required
def nursery_subjects(request):

    subjects = (
        NurserySubject.objects
        .select_related("nursery_class")
        .order_by(
            "nursery_class__order",
            "order",
            "name",
        )
    )

    search = request.GET.get("q", "").strip()
    class_id = request.GET.get("class", "").strip()

    if search:
        subjects = subjects.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(nursery_class__name__icontains=search)
        )

    if class_id.isdigit():
        subjects = subjects.filter(
            nursery_class_id=int(class_id)
        )
    else:
        class_id = ""

    context = {
        "subjects": subjects,
        "subject_count": subjects.count(),
        "classes": NurseryClass.objects.all(),
        "selected_class": class_id,
        "search": search,
        "nav_active": "nursery_subjects",
    }

    return render(
        request,
        "admin_dashboard/nursery/subjects.html",
        context,
    )


# ============================================================
# NURSERY TERMS
# ============================================================

@admin_required
def nursery_terms(request):

    terms = (
        NurseryTerm.objects
        .select_related(
            "nursery_subject",
            "nursery_subject__nursery_class",
        )
        .order_by(
            "nursery_subject__nursery_class__order",
            "nursery_subject__order",
            "order",
        )
    )

    search = request.GET.get("q", "").strip()

    if search:
        terms = terms.filter(
            Q(name__icontains=search)
            | Q(nursery_subject__name__icontains=search)
            | Q(
                nursery_subject__nursery_class__name__icontains=search
            )
        )

    context = {
        "terms": terms,
        "term_count": terms.count(),
        "search": search,
        "nav_active": "nursery_terms",
    }

    return render(
        request,
        "admin_dashboard/nursery/terms.html",
        context,
    )


# ============================================================
# NURSERY WEEKS
# ============================================================

@admin_required
def nursery_weeks(request):

    weeks = (
        NurseryWeek.objects
        .select_related(
            "nursery_term",
            "nursery_term__nursery_subject",
            "nursery_term__nursery_subject__nursery_class",
        )
        .order_by(
            "nursery_term__nursery_subject__nursery_class__order",
            "nursery_term__nursery_subject__order",
            "nursery_term__order",
            "number",
        )
    )

    search = request.GET.get("q", "").strip()

    if search:
        weeks = weeks.filter(
            Q(title__icontains=search)
            | Q(nursery_term__name__icontains=search)
            | Q(
                nursery_term__nursery_subject__name__icontains=search
            )
            | Q(
                nursery_term__nursery_subject__nursery_class__name__icontains=search
            )
        )

    context = {
        "weeks": weeks,
        "week_count": weeks.count(),
        "search": search,
        "nav_active": "nursery_weeks",
    }

    return render(
        request,
        "admin_dashboard/nursery/weeks.html",
        context,
    )


# ============================================================
# NURSERY LESSONS
# ============================================================

@admin_required
def nursery_lessons(request):

    lessons = (
        NurseryCurriculumLesson.objects
        .select_related(
            "nursery_week",
            "nursery_week__nursery_term",
            "nursery_week__nursery_term__nursery_subject",
            "nursery_week__nursery_term__nursery_subject__nursery_class",
        )
        .order_by(
            "nursery_week__nursery_term__nursery_subject__nursery_class__order",
            "nursery_week__nursery_term__nursery_subject__order",
            "nursery_week__nursery_term__order",
            "nursery_week__number",
            "order",
        )
    )

    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    if search:
        lessons = lessons.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(
                nursery_week__nursery_term__nursery_subject__name__icontains=search
            )
        )

    if status == "published":
        lessons = lessons.filter(published=True)

    elif status == "draft":
        lessons = lessons.filter(published=False)

    context = {
        "lessons": lessons,
        "lesson_count": lessons.count(),
        "published_count": NurseryCurriculumLesson.objects.filter(
            published=True
        ).count(),
        "draft_count": NurseryCurriculumLesson.objects.filter(
            published=False
        ).count(),
        "search": search,
        "selected_status": status,
        "nav_active": "nursery_lessons",
    }

    return render(
        request,
        "admin_dashboard/nursery/lessons.html",
        context,
    )


# ============================================================
# NURSERY STORIES
# ============================================================

@admin_required
def nursery_stories(request):

    stories = (
        NurseryStory.objects
        .prefetch_related("nursery_classes")
        .order_by("order", "title")
    )

    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    if search:
        stories = stories.filter(
            Q(title__icontains=search)
            | Q(summary__icontains=search)
            | Q(content__icontains=search)
        )

    if status == "published":
        stories = stories.filter(published=True)

    elif status == "draft":
        stories = stories.filter(published=False)

    context = {
        "stories": stories,
        "story_count": stories.count(),
        "published_count": NurseryStory.objects.filter(
            published=True
        ).count(),
        "draft_count": NurseryStory.objects.filter(
            published=False
        ).count(),
        "search": search,
        "selected_status": status,
        "nav_active": "nursery_stories",
    }

    return render(
        request,
        "admin_dashboard/nursery/stories.html",
        context,
    )


# ============================================================
# NURSERY GAMES
# ============================================================

@admin_required
def nursery_games(request):

    games = (
        NurseryGame.objects
        .prefetch_related("nursery_classes")
        .order_by("order", "title")
    )

    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    if search:
        games = games.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(game_key__icontains=search)
            | Q(category__icontains=search)
        )

    if status == "published":
        games = games.filter(published=True)

    elif status == "draft":
        games = games.filter(published=False)

    context = {
        "games": games,
        "game_count": games.count(),
        "published_count": NurseryGame.objects.filter(
            published=True
        ).count(),
        "draft_count": NurseryGame.objects.filter(
            published=False
        ).count(),
        "search": search,
        "selected_status": status,
        "nav_active": "nursery_games",
    }

    return render(
        request,
        "admin_dashboard/nursery/games.html",
        context,
    )


# ============================================================
# NURSERY LEARNER PROGRESS
# ============================================================

@admin_required
def nursery_progress(request):

    progress_records = (
        NurseryProgress.objects
        .select_related(
            "user",
            "story",
            "game",
        )
        .order_by("-updated_at")
    )

    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    if search:
        progress_records = progress_records.filter(
            Q(user__email__icontains=search)
            | Q(user__first_name__icontains=search)
            | Q(user__last_name__icontains=search)
            | Q(story__title__icontains=search)
            | Q(game__title__icontains=search)
        )

    if status == "completed":
        progress_records = progress_records.filter(
            completed=True
        )

    elif status == "incomplete":
        progress_records = progress_records.filter(
            completed=False
        )

    context = {
        "progress_records": progress_records,
        "progress_count": progress_records.count(),
        "completed_count": NurseryProgress.objects.filter(
            completed=True
        ).count(),
        "incomplete_count": NurseryProgress.objects.filter(
            completed=False
        ).count(),
        "search": search,
        "selected_status": status,
        "nav_active": "nursery_progress",
    }

    return render(
        request,
        "admin_dashboard/nursery/progress.html",
        context,
    )


# ============================================================
# TOGGLE NURSERY CLASS AVAILABILITY
# ============================================================

@admin_required
@require_POST
def nursery_class_toggle(request, class_id):

    nursery_class = get_object_or_404(
        NurseryClass,
        pk=class_id,
    )

    nursery_class.is_active = not nursery_class.is_active

    nursery_class.save(
        update_fields=[
            "is_active",
            "updated_at",
        ]
    )

    if nursery_class.is_active:
        messages.success(
            request,
            f"{nursery_class.name} is now active.",
        )
    else:
        messages.warning(
            request,
            f"{nursery_class.name} has been deactivated.",
        )

    return redirect("admin_dashboard:nursery_classes")


# ============================================================
# TOGGLE NURSERY CONTENT PUBLISHING
# ============================================================

@admin_required
@require_POST
def nursery_content_toggle(request, content_type, content_id):

    content_models = {
        "lesson": NurseryCurriculumLesson,
        "story": NurseryStory,
        "game": NurseryGame,
    }

    model = content_models.get(content_type)

    if model is None:
        messages.error(
            request,
            "Invalid Nursery content type.",
        )
        return redirect("admin_dashboard:nursery_overview")

    content = get_object_or_404(
        model,
        pk=content_id,
    )

    content.published = not content.published

    content.save(
        update_fields=[
            "published",
            "updated_at",
        ]
    )

    if content.published:
        messages.success(
            request,
            f"{content} has been published.",
        )
    else:
        messages.warning(
            request,
            f"{content} has been unpublished.",
        )

    redirect_names = {
        "lesson": "admin_dashboard:nursery_lessons",
        "story": "admin_dashboard:nursery_stories",
        "game": "admin_dashboard:nursery_games",
    }

    return redirect(redirect_names[content_type])


# ============================================================
# REVOKE NURSERY ENROLLMENT ACCESS
# ============================================================

@admin_required
@require_POST
def nursery_enrollment_revoke(request, enrollment_id):

    enrollment = get_object_or_404(
        ProgrammeEnrollment.objects.select_related("student"),
        pk=enrollment_id,
        programme_type="nursery_class",
    )

    if enrollment.status == ProgrammeEnrollment.Status.REVOKED:
        messages.warning(
            request,
            "This enrollment has already been revoked.",
        )
    else:
        enrollment.revoke(
            reason=(
                f"Access revoked by administrator "
                f"{request.user.email}."
            )
        )

        messages.success(
            request,
            "Nursery enrollment access has been revoked.",
        )

    return redirect("admin_dashboard:nursery_enrollments")