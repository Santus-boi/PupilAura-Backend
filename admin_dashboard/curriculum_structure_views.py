
from django.contrib import messages
from django.db import IntegrityError
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from learning.models import (
    CurriculumMaterial,
    Lesson,
    Subject,
    Term,
    Week,
)

from .admin_access import admin_required
from .forms import (
    SubjectForm,
    TermForm,
    WeekForm,
)


# ============================================================
# SUBJECTS
# ============================================================

@admin_required
def subjects(request):
    subject_list = (
        Subject.objects
        .select_related(
            "school_class",
            "school_class__education_level",
        )
        .annotate(
            term_count=Count(
                "terms",
                distinct=True,
            ),
            week_count=Count(
                "terms__weeks",
                distinct=True,
            ),
            lesson_count=Count(
                "terms__weeks__lessons",
                distinct=True,
            ),
        )
        .order_by(
            "school_class__education_level__order",
            "school_class__order",
            "name",
        )
    )

    context = {
        "subjects": subject_list,
        "subject_count": Subject.objects.count(),
        "total_subjects": Subject.objects.count(),
        "total_terms": Term.objects.count(),
        "total_weeks": Week.objects.count(),
        "total_lessons": Lesson.objects.count(),
    }

    return render(
        request,
        "admin_dashboard/subjects.html",
        context,
    )


@admin_required
def subject_create(request):
    school_class_id = (
        request.GET.get("school_class")
        or request.POST.get("school_class")
    )

    if request.method == "POST":
        form = SubjectForm(request.POST)

        if form.is_valid():
            subject = form.save()

            messages.success(
                request,
                f"Subject '{subject.name}' was created successfully.",
            )

            return redirect(
                "admin_dashboard:subject_detail",
                subject_id=subject.pk,
            )

    else:
        initial = {}

        if school_class_id:
            initial["school_class"] = school_class_id

        form = SubjectForm(initial=initial)

    return render(
        request,
        "admin_dashboard/subject_form.html",
        {
            "form": form,
            "edit_mode": False,
        },
    )


@admin_required
def subject_detail(request, subject_id):
    subject = get_object_or_404(
        Subject.objects.select_related(
            "school_class",
            "school_class__education_level",
        ),
        id=subject_id,
    )

    terms = (
        subject.terms
        .all()
        .order_by(
            "order",
            "term_type",
        )
    )

    return render(
        request,
        "admin_dashboard/subject_detail.html",
        {
            "subject": subject,
            "terms": terms,
        },
    )


@admin_required
def subject_edit(request, subject_id):
    subject = get_object_or_404(
        Subject.objects.select_related(
            "school_class",
            "school_class__education_level",
        ),
        pk=subject_id,
    )

    if request.method == "POST":
        form = SubjectForm(
            request.POST,
            instance=subject,
        )

        if form.is_valid():
            subject = form.save()

            messages.success(
                request,
                f"Subject '{subject.name}' was updated successfully.",
            )

            return redirect(
                "admin_dashboard:subject_detail",
                subject_id=subject.pk,
            )

    else:
        form = SubjectForm(instance=subject)

    return render(
        request,
        "admin_dashboard/subject_form.html",
        {
            "form": form,
            "subject": subject,
            "edit_mode": True,
        },
    )


@admin_required
def subject_delete(request, subject_id):
    subject = get_object_or_404(
        Subject,
        id=subject_id,
    )

    if request.method == "POST":
        term_count = Term.objects.filter(
            subject=subject
        ).count()

        if term_count > 0:
            messages.error(
                request,
                (
                    "This subject cannot be deleted because "
                    f"it still contains {term_count} term(s). "
                    "Delete those terms first."
                ),
            )

            return redirect(
                "admin_dashboard:subject_detail",
                subject_id=subject.id,
            )

        try:
            subject.delete()

            messages.success(
                request,
                "Subject deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This subject cannot be deleted because it is still in use.",
            )

    return redirect(
        "admin_dashboard:school_class_detail",
        class_id=subject.school_class_id,
    )


# ============================================================
# TERMS
# ============================================================

@admin_required
def terms(request):
    term_list = (
        Term.objects
        .select_related(
            "subject",
            "subject__school_class",
            "subject__school_class__education_level",
        )
        .annotate(
            week_count=Count(
                "weeks",
                distinct=True,
            ),
            lesson_count=Count(
                "weeks__lessons",
                distinct=True,
            ),
        )
        .order_by(
            "subject__school_class__education_level__order",
            "subject__school_class__order",
            "subject__name",
            "order",
        )
    )

    context = {
        "terms": term_list,
        "term_count": Term.objects.count(),
        "total_terms": Term.objects.count(),
        "total_weeks": Week.objects.count(),
        "total_lessons": Lesson.objects.count(),
        "terms_mode": True,
    }

    return render(
        request,
        "admin_dashboard/terms.html",
        context,
    )


@admin_required
def term_create(request):
    subject_id = (
        request.GET.get("subject")
        or request.POST.get("subject")
    )

    if request.method == "POST":
        form = TermForm(request.POST)

        if form.is_valid():
            term = form.save()

            messages.success(
                request,
                "Term created successfully.",
            )

            return redirect(
                "admin_dashboard:term_detail",
                term_id=term.id,
            )

    else:
        form = TermForm(
            initial={
                "subject": subject_id,
            }
        )

    return render(
        request,
        "admin_dashboard/term_form.html",
        {
            "form": form,
            "term_form_mode": True,
        },
    )


@admin_required
def term_detail(request, term_id):
    term = get_object_or_404(
        Term.objects.select_related(
            "subject",
            "subject__school_class",
            "subject__school_class__education_level",
        ),
        id=term_id,
    )

    weeks = (
        term.weeks
        .all()
        .annotate(
            lesson_count=Count("lessons"),
        )
        .order_by("number")
    )

    total_weeks = weeks.count()

    total_lessons = Lesson.objects.filter(
        week__term=term
    ).count()

    curriculum_material = CurriculumMaterial.objects.filter(
        term=term
    ).first()

    context = {
        "term": term,
        "weeks": weeks,
        "total_weeks": total_weeks,
        "total_lessons": total_lessons,
        "curriculum_material": curriculum_material,
    }

    return render(
        request,
        "admin_dashboard/term_detail.html",
        context,
    )


@admin_required
def term_edit(request, term_id):
    term = get_object_or_404(
        Term.objects.select_related(
            "subject",
            "subject__school_class",
            "subject__school_class__education_level",
        ),
        pk=term_id,
    )

    if request.method == "POST":
        form = TermForm(
            request.POST,
            instance=term,
        )

        if form.is_valid():
            term = form.save()

            messages.success(
                request,
                f"Term '{term.name}' was updated successfully.",
            )

            return redirect(
                "admin_dashboard:term_detail",
                term_id=term.pk,
            )

    else:
        form = TermForm(
            instance=term,
        )

    return render(
        request,
        "admin_dashboard/term_form.html",
        {
            "form": form,
            "term": term,
            "edit_mode": True,
        },
    )


@admin_required
def term_delete(request, term_id):
    term = get_object_or_404(
        Term.objects.select_related(
            "subject",
        ),
        id=term_id,
    )

    if request.method == "POST":
        week_count = Week.objects.filter(
            term=term
        ).count()

        if week_count > 0:
            messages.error(
                request,
                (
                    "This term cannot be deleted because "
                    f"it still contains {week_count} week(s). "
                    "Delete those weeks first."
                ),
            )

            return redirect(
                "admin_dashboard:term_detail",
                term_id=term.id,
            )

        subject_id = term.subject_id

        try:
            term.delete()

            messages.success(
                request,
                "Term deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This term cannot be deleted because it is still in use.",
            )

        return redirect(
            "admin_dashboard:subject_detail",
            subject_id=subject_id,
        )

    return redirect(
        "admin_dashboard:term_detail",
        term_id=term.id,
    )


# ============================================================
# WEEKS
# ============================================================

@admin_required
def weeks(request):
    week_list = (
        Week.objects
        .select_related(
            "term",
            "term__subject",
            "term__subject__school_class",
            "term__subject__school_class__education_level",
        )
        .annotate(
            lesson_count=Count(
                "lessons",
                distinct=True,
            ),
        )
        .order_by(
            "term__subject__school_class__education_level__order",
            "term__subject__school_class__order",
            "term__subject__name",
            "term__order",
            "number",
        )
    )

    context = {
        "weeks": week_list,
        "week_count": Week.objects.count(),
        "total_weeks": Week.objects.count(),
        "total_lessons": Lesson.objects.count(),
        "weeks_mode": True,
    }

    return render(
        request,
        "admin_dashboard/weeks.html",
        context,
    )


@admin_required
def week_create(request):
    term_id = (
        request.GET.get("term")
        or request.POST.get("term")
    )

    if request.method == "POST":
        form = WeekForm(request.POST)

        if form.is_valid():
            week = form.save()

            messages.success(
                request,
                "Week created successfully.",
            )

            return redirect(
                "admin_dashboard:week_detail",
                week_id=week.id,
            )

    else:
        form = WeekForm(
            initial={
                "term": term_id,
            }
        )

    return render(
        request,
        "admin_dashboard/week_form.html",
        {
            "form": form,
            "week_form_mode": True,
        },
    )


@admin_required
def week_detail(request, week_id):
    week = get_object_or_404(
        Week.objects.select_related(
            "term",
            "term__subject",
            "term__subject__school_class",
            "term__subject__school_class__education_level",
        ),
        id=week_id,
    )

    lessons = (
        week.lessons
        .order_by("order")
    )

    total_lessons = lessons.count()

    curriculum_material = CurriculumMaterial.objects.filter(
        week=week
    ).first()

    return render(
        request,
        "admin_dashboard/week_detail.html",
        {
            "week": week,
            "lessons": lessons,
            "total_lessons": total_lessons,
            "curriculum_material": curriculum_material,
        },
    )


@admin_required
def week_edit(request, week_id):
    week = get_object_or_404(
        Week,
        id=week_id,
    )

    if request.method == "POST":
        form = WeekForm(
            request.POST,
            instance=week,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Week updated successfully.",
            )

            return redirect(
                "admin_dashboard:curriculum"
            )

    else:
        form = WeekForm(
            instance=week
        )

    return render(
        request,
        "admin_dashboard/week_form.html",
        {
            "form": form,
            "week": week,
            "week_edit_mode": True,
        },
    )


@admin_required
def week_delete(request, week_id):
    week = get_object_or_404(
        Week.objects.select_related(
            "term",
        ),
        id=week_id,
    )

    if request.method == "POST":
        lesson_count = Lesson.objects.filter(
            week=week
        ).count()

        if lesson_count > 0:
            messages.error(
                request,
                (
                    "This week cannot be deleted because "
                    f"it still contains {lesson_count} lesson(s). "
                    "Delete those lessons first."
                ),
            )

            return redirect(
                "admin_dashboard:week_detail",
                week_id=week.id,
            )

        term_id = week.term_id

        try:
            week.delete()

            messages.success(
                request,
                "Week deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This week cannot be deleted because it is still in use.",
            )

        return redirect(
            "admin_dashboard:term_detail",
            term_id=term_id,
        )

    return redirect(
        "admin_dashboard:week_detail",
        week_id=week.id,
    )
