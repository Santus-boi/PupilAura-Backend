
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from exam_prep.models import ExamSyllabus
from learning.models import (
    CurriculumMaterial,
    EducationLevel,
    SchoolClass,
    Term,
)


@login_required
def document_library(request):
    """
    Student library for published examination syllabuses
    and school schemes of work.
    """

    if getattr(request.user, "role", None) != "student":
        raise PermissionDenied(
            "Only student accounts can access this library."
        )

    # ---------------------------------------------------------
    # EXAMINATION SYLLABUSES
    # ---------------------------------------------------------

    syllabuses = (
        ExamSyllabus.objects
        .filter(
            published=True,
        )
        .exclude(
            pdf_file="",
        )
        .select_related(
            "subject",
            "subject__exam",
        )
        .order_by(
            "subject__exam__order",
            "subject__exam__name",
            "subject__order",
            "subject__name",
        )
    )

    selected_exam = request.GET.get("exam", "").strip()
    selected_subject = request.GET.get("subject", "").strip()

    if selected_exam.isdigit():
        syllabuses = syllabuses.filter(
            subject__exam_id=int(selected_exam),
        )

    if selected_subject.isdigit():
        syllabuses = syllabuses.filter(
            subject_id=int(selected_subject),
        )

    exams = (
        ExamSyllabus.objects
        .filter(
            published=True,
        )
        .exclude(
            pdf_file="",
        )
        .values(
            "subject__exam_id",
            "subject__exam__name",
        )
        .distinct()
        .order_by(
            "subject__exam__name",
        )
    )

    subjects = (
        ExamSyllabus.objects
        .filter(
            published=True,
        )
        .exclude(
            pdf_file="",
        )
        .select_related("subject")
        .values(
            "subject_id",
            "subject__name",
            "subject__exam_id",
        )
        .distinct()
        .order_by(
            "subject__name",
        )
    )

    # ---------------------------------------------------------
    # SCHOOL SCHEMES OF WORK
    # ---------------------------------------------------------

    schemes = (
        CurriculumMaterial.objects
        .filter(
            published=True,
        )
        .exclude(
            file="",
        )
        .select_related(
            "term",
            "term__subject",
            "term__subject__school_class",
            "term__subject__school_class__education_level",
            "week",
            "week__term",
            "week__term__subject",
            "week__term__subject__school_class",
            "week__term__subject__school_class__education_level",
        )
    )

    selected_level = request.GET.get("level", "").strip()
    selected_class = request.GET.get("school_class", "").strip()
    selected_term = request.GET.get("term", "").strip()

    if selected_level.isdigit():
        schemes = schemes.filter(
            models_school_level_filter(int(selected_level))
        )

    if selected_class.isdigit():
        schemes = schemes.filter(
            models_school_class_filter(int(selected_class))
        )

    if selected_term in ("first", "second", "third"):
        schemes = schemes.filter(
            models_school_term_filter(selected_term)
        )

    schemes = schemes.order_by(
        "term__subject__school_class__education_level__order",
        "term__subject__school_class__order",
        "term__subject__name",
        "term__order",
        "week__number",
        "title",
    )

    education_levels = EducationLevel.objects.filter(
        curriculum_materials__published=True,
    ).distinct().order_by("order") if False else EducationLevel.objects.all()

    school_classes = SchoolClass.objects.select_related(
        "education_level",
    ).order_by(
        "education_level__order",
        "order",
    )

    context = {
        "syllabuses": syllabuses,
        "exams": exams,
        "subjects": subjects,
        "schemes": schemes,
        "education_levels": education_levels,
        "school_classes": school_classes,
        "selected_exam": selected_exam,
        "selected_subject": selected_subject,
        "selected_level": selected_level,
        "selected_class": selected_class,
        "selected_term": selected_term,
        "nav_active": "documents",
    }

    return render(
        request,
        "student/document_library.html",
        context,
    )


def models_school_level_filter(level_id):
    from django.db.models import Q

    return (
        Q(term__subject__school_class__education_level_id=level_id)
        | Q(week__term__subject__school_class__education_level_id=level_id)
    )


def models_school_class_filter(class_id):
    from django.db.models import Q

    return (
        Q(term__subject__school_class_id=class_id)
        | Q(week__term__subject__school_class_id=class_id)
    )


def models_school_term_filter(term_type):
    from django.db.models import Q

    return (
        Q(term__term_type=term_type)
        | Q(week__term__term_type=term_type)
    )
