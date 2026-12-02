
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from learning.models import (
    Course,
    EducationLevel,
    Lesson,
    SchoolClass,
    Subject,
    Term,
    Week,
)

from .admin_access import admin_required
from .forms import (
    EducationLevelForm,
    SchoolClassForm,
)


# ============================================================
# CURRICULUM OVERVIEW
# ============================================================

@admin_required
def curriculum(request):
    education_levels = (
        EducationLevel.objects
        .annotate(
            class_count=Count("classes"),
            subject_count=Count("classes__subjects"),
            lesson_count=Count(
                "classes__subjects__terms__weeks__lessons"
            ),
        )
        .order_by(
            "order",
            "name",
        )
    )

    total_education_levels = EducationLevel.objects.count()
    total_school_classes = SchoolClass.objects.count()
    total_subjects = Subject.objects.count()
    total_terms = Term.objects.count()
    total_weeks = Week.objects.count()
    total_lessons = Lesson.objects.count()

    total_courses = Course.objects.count()
    published_courses = Course.objects.filter(
        published=True
    ).count()

    context = {
        "education_levels": education_levels,
        "total_education_levels": total_education_levels,
        "total_school_classes": total_school_classes,
        "total_subjects": total_subjects,
        "total_terms": total_terms,
        "total_weeks": total_weeks,
        "total_lessons": total_lessons,
        "total_courses": total_courses,
        "published_courses": published_courses,
    }

    return render(
        request,
        "admin_dashboard/curriculum.html",
        context,
    )


# ============================================================
# EDUCATION LEVELS
# ============================================================

@admin_required
def education_levels(request):
    education_levels = (
        EducationLevel.objects
        .annotate(
            class_count=Count("classes"),
            subject_count=Count("classes__subjects"),
            lesson_count=Count(
                "classes__subjects__terms__weeks__lessons"
            ),
        )
        .order_by(
            "order",
            "name",
        )
    )

    total_levels = EducationLevel.objects.count()
    total_classes = SchoolClass.objects.count()
    total_subjects = Subject.objects.count()
    total_lessons = Lesson.objects.count()

    context = {
        "education_levels": education_levels,
        "total_levels": total_levels,
        "total_classes": total_classes,
        "total_subjects": total_subjects,
        "total_lessons": total_lessons,

        # Compatibility with existing template.
        "total_education_levels": total_levels,
        "total_school_classes": total_classes,
    }

    return render(
        request,
        "admin_dashboard/education_levels.html",
        context,
    )


@admin_required
def education_level_create(request):
    if request.method == "POST":
        form = EducationLevelForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Education level created successfully.",
            )

            return redirect(
                "admin_dashboard:education_levels"
            )
    else:
        form = EducationLevelForm()

    return render(
        request,
        "admin_dashboard/education_level_form.html",
        {
            "form": form,
            "title": "Create Education Level",
        },
    )


@login_required
def education_level_detail(request, level_id):
    level = get_object_or_404(
        EducationLevel,
        id=level_id,
    )

    school_classes = (
        level.classes
        .all()
        .annotate(
            subject_count=Count("subjects"),
        )
        .order_by(
            "order",
            "name",
        )
    )

    total_classes = school_classes.count()

    total_subjects = Subject.objects.filter(
        school_class__education_level=level
    ).count()

    total_lessons = Lesson.objects.filter(
        week__term__subject__school_class__education_level=level
    ).count()

    context = {
        "education_level": level,
        "school_classes": school_classes,
        "total_classes": total_classes,
        "total_subjects": total_subjects,
        "total_lessons": total_lessons,
    }

    return render(
        request,
        "admin_dashboard/education_level_detail.html",
        context,
    )


@admin_required
def education_level_edit(request, level_id):
    level = get_object_or_404(
        EducationLevel,
        id=level_id,
    )

    if request.method == "POST":
        form = EducationLevelForm(
            request.POST,
            instance=level,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Education level updated successfully.",
            )

            return redirect(
                "admin_dashboard:education_levels"
            )
    else:
        form = EducationLevelForm(
            instance=level
        )

    return render(
        request,
        "admin_dashboard/education_level_form.html",
        {
            "form": form,
            "education_level": level,
            "title": "Edit Education Level",
        },
    )


@admin_required
def education_level_delete(request, level_id):
    education_level = get_object_or_404(
        EducationLevel,
        id=level_id,
    )

    if request.method == "POST":
        class_count = SchoolClass.objects.filter(
            education_level=education_level
        ).count()

        if class_count > 0:
            messages.error(
                request,
                (
                    "This education level cannot be deleted because "
                    f"it still contains {class_count} school class(es). "
                    "Delete or move those classes first."
                ),
            )

            return redirect(
                "admin_dashboard:education_levels"
            )

        try:
            education_level.delete()

            messages.success(
                request,
                "Education level deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This education level cannot be deleted because it is still in use.",
            )

    return redirect(
        "admin_dashboard:education_levels"
    )


# ============================================================
# SCHOOL CLASSES
# ============================================================

@admin_required
def school_classes(request):
    school_classes = (
        SchoolClass.objects
        .select_related(
            "education_level",
        )
        .annotate(
            subject_count=Count(
                "subjects",
                distinct=True,
            ),
            lesson_count=Count(
                "subjects__terms__weeks__lessons",
                distinct=True,
            ),
        )
        .order_by(
            "education_level__order",
            "order",
            "name",
        )
    )

    context = {
        "school_classes": school_classes,

        "total_school_classes": SchoolClass.objects.count(),
        "total_education_levels": EducationLevel.objects.count(),
        "total_subjects": Subject.objects.count(),
        "total_lessons": Lesson.objects.count(),
    }

    return render(
        request,
        "admin_dashboard/school_classes.html",
        context,
    )


@admin_required
def school_class_create(request):
    education_level_id = (
        request.GET.get("education_level")
        or request.POST.get("education_level")
    )

    if request.method == "POST":
        form = SchoolClassForm(request.POST)

        if form.is_valid():
            school_class = form.save()

            messages.success(
                request,
                f"School class '{school_class.name}' was created successfully.",
            )

            return redirect(
                "admin_dashboard:school_class_detail",
                class_id=school_class.pk,
            )

    else:
        initial = {}

        if education_level_id:
            initial["education_level"] = education_level_id

        form = SchoolClassForm(initial=initial)

    return render(
        request,
        "admin_dashboard/school_class_form.html",
        {
            "form": form,
            "edit_mode": False,
        },
    )


@admin_required
def school_class_edit(request, class_id):
    school_class = get_object_or_404(
        SchoolClass.objects.select_related("education_level"),
        pk=class_id,
    )

    if request.method == "POST":
        form = SchoolClassForm(
            request.POST,
            instance=school_class,
        )

        if form.is_valid():
            school_class = form.save()

            messages.success(
                request,
                f"School class '{school_class.name}' was updated successfully.",
            )

            return redirect(
                "admin_dashboard:school_class_detail",
                class_id=school_class.pk,
            )

    else:
        form = SchoolClassForm(instance=school_class)

    return render(
        request,
        "admin_dashboard/school_class_form.html",
        {
            "form": form,
            "school_class": school_class,
            "edit_mode": True,
        },
    )


@admin_required
def school_class_detail(request, class_id):
    school_class = get_object_or_404(
        SchoolClass.objects.select_related(
            "education_level"
        ),
        id=class_id,
    )

    subjects = (
        school_class.subjects
        .all()
        .order_by("name")
    )

    return render(
        request,
        "admin_dashboard/school_class_detail.html",
        {
            "school_class": school_class,
            "subjects": subjects,
        },
    )


@admin_required
def school_class_delete(request, class_id):
    school_class = get_object_or_404(
        SchoolClass,
        id=class_id,
    )

    if request.method == "POST":
        subject_count = Subject.objects.filter(
            school_class=school_class
        ).count()

        if subject_count > 0:
            messages.error(
                request,
                (
                    "This school class cannot be deleted because "
                    f"it still contains {subject_count} subject(s). "
                    "Delete those subjects first."
                ),
            )

            return redirect(
                "admin_dashboard:school_classes"
            )

        try:
            school_class.delete()

            messages.success(
                request,
                "School class deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This school class cannot be deleted because it is still in use.",
            )

    return redirect(
        "admin_dashboard:school_classes"
    )
