
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Prefetch
from django.shortcuts import render

from exam_prep.models import ExamSyllabus, SyllabusTopic
from learning.models import (
    CurriculumMaterial,
    EducationLevel,
    SchoolClass,
)


@login_required
def document_library(request):
    """Display examination syllabuses and term-based school schemes."""

    if getattr(request.user, "role", None) != "student":
        raise PermissionDenied(
            "Only student accounts can access this library."
        )

    # EXAMINATION SYLLABUSES
    # Each syllabus displays its published topics in the official order.
    published_topics = (
        SyllabusTopic.objects.filter(
            published=True,
        ).order_by(
            "order",
            "title",
        )
    )

    syllabus_documents = ExamSyllabus.objects.filter(
        published=True,
        pdf_file__isnull=False,
    ).exclude(
        pdf_file="",
    )

    syllabuses = syllabus_documents.select_related(
        "subject",
        "subject__exam",
    ).prefetch_related(
        Prefetch(
            "topics",
            queryset=published_topics,
        )
    ).order_by(
        "subject__exam__order",
        "subject__exam__name",
        "subject__order",
        "subject__name",
    )

    selected_exam = request.GET.get("exam", "").strip()
    selected_subject = request.GET.get("subject", "").strip()

    if selected_exam.isdigit():
        syllabuses = syllabuses.filter(
            subject__exam_id=int(selected_exam)
        )

    if selected_subject.isdigit():
        syllabuses = syllabuses.filter(
            subject_id=int(selected_subject)
        )

    exams = syllabus_documents.values(
        "subject__exam_id",
        "subject__exam__name",
    ).distinct().order_by(
        "subject__exam__name",
    )

    subjects = syllabus_documents.values(
        "subject_id",
        "subject__name",
        "subject__exam_id",
    ).distinct().order_by(
        "subject__name",
    )

    # SCHOOL SCHEMES OF WORK
    # Only term-based documents appear here.
    # Weekly curriculum materials are not school schemes of work.
    schemes = CurriculumMaterial.objects.filter(
        published=True,
        file__isnull=False,
        term__isnull=False,
        week__isnull=True,
    ).exclude(
        file="",
    ).select_related(
        "term",
        "term__subject",
        "term__subject__school_class",
        "term__subject__school_class__education_level",
    )

    selected_level = request.GET.get("level", "").strip()
    selected_class = request.GET.get("school_class", "").strip()
    selected_term = request.GET.get("term", "").strip()

    if selected_level.isdigit():
        schemes = schemes.filter(
            term__subject__school_class__education_level_id=int(
                selected_level
            )
        )

    if selected_class.isdigit():
        schemes = schemes.filter(
            term__subject__school_class_id=int(selected_class)
        )

    if selected_term in ("first", "second", "third"):
        schemes = schemes.filter(
            term__term_type=selected_term
        )

    schemes = schemes.order_by(
        "term__subject__school_class__education_level__order",
        "term__subject__school_class__order",
        "term__term_type",
        "term__subject__name",
        "title",
    )

    education_levels = EducationLevel.objects.all().order_by(
        "order"
    )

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
