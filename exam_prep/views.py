
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from payments.models import ContentType
from payments.services import has_access

from .models import (
    Exam,
    ExamSubject,
    ExamYear,
    ExamYearSubject,
    ExamSyllabus,
    SyllabusTopic,
    TopicLesson,
    ExamResource,
    ExamAttempt,
    ExamAnswer,
    LessonProgress,
    TopicProgress,
)


# ==============================================================
# STUDENT ACCESS
# ==============================================================

def student_only(request):
    if not request.user.is_authenticated:
        return None

    if request.user.role != "student":
        return None

    return request.user


# ==============================================================
# ACCESS HELPERS
# ==============================================================

def _has_exam_access(request, exam):
    return has_access(
        request.user,
        ContentType.EXAM,
        exam.id,
    )


def _require_exam_access(request, exam):
    """
    Allow access to free exams and students with valid paid access.
    Redirect everyone else to the exam checkout page.
    """
    exam_access = _has_exam_access(request, exam)

    if exam_access.has_access:
        return None

    return redirect(
        "payments:checkout",
        content_type=ContentType.EXAM,
        content_id=exam.id,
    )


def _has_resource_access(request, resource):
    return has_access(
        request.user,
        ContentType.EXAM_RESOURCE,
        resource.id,
    )


def _resource_is_free(resource):
    return resource.price is None or resource.price <= 0


def _exam_is_free(exam):
    return exam.price is None or exam.price <= 0


def _attach_resource_access(request, resources, exam_access):
    for resource in resources:
        resource.is_free = _resource_is_free(resource)

        if exam_access.has_access:
            resource.has_access = True
            resource.via_exam = True
            resource.via_resource = False

        elif resource.is_free:
            resource.has_access = True
            resource.via_exam = False
            resource.via_resource = False

        else:
            resource_access = _has_resource_access(
                request,
                resource,
            )

            resource.has_access = resource_access.has_access
            resource.via_exam = False
            resource.via_resource = resource_access.has_access


def _can_access_resource(request, resource, exam_access=None):
    if exam_access is None:
        exam_access = _has_exam_access(
            request,
            resource.exam,
        )

    if exam_access.has_access:
        return True

    if _resource_is_free(resource):
        return True

    return _has_resource_access(
        request,
        resource,
    ).has_access


def _get_published_resource_questions(resource):
    return (
        resource.questions.filter(
            published=True,
            question_type="mcq",
        )
        .prefetch_related("choices")
        .order_by(
            "order",
            "question_number",
        )
    )


def _get_published_lessons(topic):
    return TopicLesson.objects.filter(
        topic=topic,
        published=True,
    ).order_by(
        "order",
        "title",
    )


def _get_published_preparation_years(subject):
    """
    Return only years that have a published year-subject
    registration and a published syllabus for this subject.
    """

    year_ids = ExamYearSubject.objects.filter(
        subject=subject,
        published=True,
        year__published=True,
        syllabus__published=True,
    ).values_list(
        "year_id",
        flat=True,
    )

    return (
        ExamYear.objects.filter(
            id__in=year_ids,
            exam=subject.exam,
            published=True,
        )
        .order_by("-year")
    )


def _get_published_preparation_topic(topic_id):
    return get_object_or_404(
        SyllabusTopic.objects.select_related(
            "syllabus",
            "syllabus__year_subject",
            "syllabus__year_subject__year",
            "syllabus__year_subject__subject",
            "syllabus__year_subject__subject__exam",
        ),
        id=topic_id,
        published=True,
        syllabus__published=True,
        syllabus__year_subject__published=True,
        syllabus__year_subject__year__published=True,
        syllabus__year_subject__subject__published=True,
        syllabus__year_subject__subject__exam__published=True,
    )


# ==============================================================
# EXAM HOME
# ==============================================================


def exam_home(request):
    student = student_only(request)

    exams = Exam.objects.filter(
        published=True,
    ).order_by(
        "order",
        "name",
    )

    return render(
        request,
        "exam_prep/home.html",
        {
            "student": student,
            "exams": exams,
        },
    )

# ==============================================================
# EXAM DETAIL
# ==============================================================


def exam_detail(request, exam_id):
    student = student_only(request)

    exam = get_object_or_404(
        Exam,
        id=exam_id,
        published=True,
    )

    if student:
        exam_access = _has_exam_access(request, exam)
    else:
        exam_access = {"has_access": False}

    subjects = ExamSubject.objects.filter(
        exam=exam,
        published=True,
    ).order_by(
        "order",
        "name",
    )

    return render(
        request,
        "exam_prep/exam_detail.html",
        {
            "student": student,
            "exam": exam,
            "subjects": subjects,
            "exam_access": exam_access,
            "exam_free": _exam_is_free(exam),
        },
    )



# ==============================================================
# EXAM PRACTICE ENTRY
# ==============================================================

@login_required
def exam_practice(request, exam_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    exam = get_object_or_404(
        Exam,
        id=exam_id,
        published=True,
    )

    subjects = ExamSubject.objects.filter(
        exam=exam,
        published=True,
    ).order_by(
        "order",
        "name",
    )

    exam_access = _has_exam_access(
        request,
        exam,
    )

    return render(
        request,
        "exam_prep/exam_practice.html",
        {
            "student": student,
            "exam": exam,
            "subjects": subjects,
            "exam_access": exam_access,
            "exam_free": _exam_is_free(exam),
        },
    )


# ==============================================================
# EXAM PREPARATION ENTRY
# ==============================================================


@login_required
def exam_preparation(request, exam_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    exam = get_object_or_404(
        Exam,
        id=exam_id,
        published=True,
    )

    access_redirect = _require_exam_access(
        request,
        exam,
    )

    if access_redirect:
        return access_redirect

    subjects = ExamSubject.objects.filter(
        exam=exam,
        published=True,
    ).order_by(
        "order",
        "name",
    )

    return render(
        request,
        "exam_prep/exam_preparation.html",
        {
            "student": student,
            "exam": exam,
            "subjects": subjects,
        },
    )


# ==============================================================
# PRACTICE SUBJECT DETAIL
# ==============================================================

@login_required
def subject_detail(request, subject_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    subject = get_object_or_404(
        ExamSubject.objects.select_related("exam"),
        id=subject_id,
        published=True,
        exam__published=True,
    )

    exam_access = _has_exam_access(
        request,
        subject.exam,
    )

    years = ExamYear.objects.filter(
        exam=subject.exam,
        published=True,
    ).order_by("-year")

    return render(
        request,
        "exam_prep/subject_detail.html",
        {
            "student": student,
            "subject": subject,
            "years": years,
            "exam_access": exam_access,
            "exam_free": _exam_is_free(subject.exam),
        },
    )



@login_required
def subject_resources(request, subject_id, resource_type):
    student = student_only(request)

    if student is None:
        return redirect("/")

    subject = get_object_or_404(
        ExamSubject.objects.select_related("exam"),
        id=subject_id,
        published=True,
        exam__published=True,
    )

    resource_nav = [
        ("past-questions", "Past Questions", "bi-file-earmark-text"),
        ("solutions", "Solutions & Answers", "bi-check2-square"),
        ("lessons", "Lesson Questions", "bi-journal-bookmark"),
        ("topic-exercises", "Topic Exercises", "bi-pencil-square"),
        ("practical", "Practical", "bi-tools"),
        ("mock-exams", "Mock Examinations", "bi-stopwatch"),
        ("revision", "Revision", "bi-arrow-repeat"),
    ]

    resource_types = {
        "past-questions": "past_questions",
        "solutions": "solutions",
        "lessons": "lesson",
        "topic-exercises": "topic_exercise",
        "practical": "practical",
        "mock-exams": "mock_exam",
        "revision": "revision",
    }

    selected_type = resource_types.get(resource_type)

    if not selected_type:
        from django.http import Http404
        raise Http404("Resource category not found.")

    exam_access = _has_exam_access(
        request,
        subject.exam,
    )

    context = {
        "student": student,
        "subject": subject,
        "resource_type": selected_type,
        "resource_type_slug": resource_type,
        "resource_nav": resource_nav,
        "exam_access": exam_access,
        "years": [],
        "resources": [],
    }

    if selected_type == "past_questions":
        years = list(
            ExamYear.objects.filter(
                exam=subject.exam,
                published=True,
                resources__subject=subject,
                resources__resource_type="past_questions",
                resources__published=True,
            )
            .distinct()
            .order_by("-year")
        )

        context["years"] = years

    else:
        resources = list(
            ExamResource.objects.filter(
                exam=subject.exam,
                subject=subject,
                resource_type=selected_type,
                published=True,
            )
            .select_related(
                "exam",
                "subject",
                "year",
                "topic",
                "year_subject",
            )
            .order_by("order", "title")
        )

        _attach_resource_access(
            request,
            resources,
            exam_access,
        )

        context["resources"] = resources

    return render(
        request,
        "exam_prep/subject_resources.html",
        context,
    )

# ==============================================================
# PRACTICE YEAR DETAIL
# ==============================================================


@login_required
def year_detail(request, subject_id, year_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    subject = get_object_or_404(
        ExamSubject.objects.select_related("exam"),
        id=subject_id,
        published=True,
        exam__published=True,
    )

    year = get_object_or_404(
        ExamYear.objects.filter(
            exam=subject.exam,
            published=True,
            resources__subject=subject,
            resources__resource_type="past_questions",
            resources__published=True,
        ).distinct(),
        id=year_id,
    )

    exam_access = _has_exam_access(
        request,
        subject.exam,
    )

    resources = list(
        ExamResource.objects.filter(
            exam=subject.exam,
            subject=subject,
            year=year,
            resource_type="past_questions",
            published=True,
        )
        .select_related(
            "exam",
            "subject",
            "year",
        )
        .order_by("order", "title")
    )

    _attach_resource_access(
        request,
        resources,
        exam_access,
    )

    return render(
        request,
        "exam_prep/year_detail.html",
        {
            "student": student,
            "subject": subject,
            "year": year,
            "resources": resources,
            "exam_access": exam_access,
            "exam_free": _exam_is_free(subject.exam),
        },
    )


# ==============================================================
# PREPARATION SUBJECT
# ==============================================================
@login_required
def preparation_subject(request, subject_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    subject = get_object_or_404(
        ExamSubject.objects.select_related("exam"),
        id=subject_id,
        published=True,
        exam__published=True,
    )

    access_redirect = _require_exam_access(
        request,
        subject.exam,
    )

    if access_redirect:
        return access_redirect

    syllabus = (
        ExamSyllabus.objects
        .filter(
            year_subject__subject=subject,
            year_subject__published=True,
            year_subject__year__published=True,
            published=True,
        )
        .select_related(
            "year_subject",
            "year_subject__year",
        )
        .order_by("-year_subject__year__year")
        .first()
    )

    topics = []

    if syllabus:
        topics = list(
            SyllabusTopic.objects.filter(
                syllabus=syllabus,
                published=True,
            ).order_by("order", "title")
        )

        progress_records = {
            item.topic_id: item
            for item in TopicProgress.objects.filter(
                student=student,
                topic__in=topics,
            )
        }

        for topic in topics:
            topic.progress_record = progress_records.get(topic.id)
            topic.lessons_count = _get_published_lessons(
                topic
            ).count()

    return render(
        request,
        "exam_prep/preparation_subject.html",
        {
            "student": student,
            "subject": subject,
            "syllabus": syllabus,
            "topics": topics,
        },
    )


# ==============================================================
# PREPARATION YEAR
# ==============================================================


@login_required
def preparation_year(request, subject_id, year_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    subject = get_object_or_404(
        ExamSubject.objects.select_related("exam"),
        id=subject_id,
        published=True,
        exam__published=True,
    )

    year = get_object_or_404(
        ExamYear,
        id=year_id,
        exam=subject.exam,
        published=True,
    )

    access_redirect = _require_exam_access(
        request,
        subject.exam,
    )

    if access_redirect:
        return access_redirect

    year_subject = get_object_or_404(
        ExamYearSubject.objects.select_related(
            "year",
            "subject",
        ),
        year=year,
        subject=subject,
        published=True,
    )

    syllabus = ExamSyllabus.objects.filter(
        year_subject=year_subject,
        published=True,
    ).first()

    topics = []

    if syllabus:
        topics = list(
            SyllabusTopic.objects.filter(
                syllabus=syllabus,
                published=True,
            ).order_by(
                "order",
                "title",
            )
        )

        progress_records = {
            item.topic_id: item
            for item in TopicProgress.objects.filter(
                student=student,
                topic__in=topics,
            )
        }

        for topic in topics:
            topic.progress_record = progress_records.get(
                topic.id
            )

            topic.lessons_count = _get_published_lessons(
                topic
            ).count()

    return render(
        request,
        "exam_prep/preparation_year.html",
        {
            "student": student,
            "subject": subject,
            "year": year,
            "year_subject": year_subject,
            "syllabus": syllabus,
            "topics": topics,
        },
    )

# ==============================================================
# PREPARATION TOPIC
# ==============================================================

@login_required
def preparation_topic(request, topic_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    topic = _get_published_preparation_topic(topic_id)

    exam = topic.syllabus.year_subject.subject.exam

    access_redirect = _require_exam_access(
        request,
        exam,
    )

    if access_redirect:
        return access_redirect

    progress, created = TopicProgress.objects.get_or_create(
        student=student,
        topic=topic,
    )

    if progress.status == "not_started":
        progress.status = "in_progress"
        progress.started_at = timezone.now()

    progress.last_accessed = timezone.now()

    progress.save(
        update_fields=[
            "status",
            "started_at",
            "last_accessed",
        ]
    )

    lessons = list(
        _get_published_lessons(topic)
    )

    completed_lesson_ids = set(
        LessonProgress.objects.filter(
            student=student,
            lesson__in=lessons,
            completed=True,
        ).values_list(
            "lesson_id",
            flat=True,
        )
    )

    for lesson in lessons:
        lesson.is_completed = (
            lesson.id in completed_lesson_ids
        )

    return render(
        request,
        "exam_prep/preparation_topic.html",
        {
            "student": student,
            "topic": topic,
            "syllabus": topic.syllabus,
            "subject": topic.syllabus.year_subject.subject,
            "year": topic.syllabus.year_subject.year,
            "lessons": lessons,
            "topic_progress": progress,
            "completed_lessons": len(completed_lesson_ids),
            "total_lessons": len(lessons),
        },
    )




# ==============================================================
# PREPARATION LESSON
# ==============================================================


def preparation_lesson(request, lesson_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    lesson = get_object_or_404(
        TopicLesson.objects.select_related(
            "topic",
            "topic__syllabus",
            "topic__syllabus__year_subject",
            "topic__syllabus__year_subject__year",
            "topic__syllabus__year_subject__subject",
            "topic__syllabus__year_subject__subject__exam",
        ).prefetch_related(
            "sections__columns",
            "sections__rows__cells",
            "sections__images",
        ),
        id=lesson_id,
        published=True,
        topic__published=True,
        topic__syllabus__published=True,
        topic__syllabus__year_subject__published=True,
        topic__syllabus__year_subject__year__published=True,
        topic__syllabus__year_subject__subject__published=True,
        topic__syllabus__year_subject__subject__exam__published=True,
    )

    exam = lesson.topic.syllabus.year_subject.subject.exam

    access_redirect = _require_exam_access(
        request,
        exam,
    )

    if access_redirect:
        return access_redirect

    progress, created = LessonProgress.objects.get_or_create(
        student=student,
        lesson=lesson,
    )

    if request.method == "POST":
        action = request.POST.get("action")

        if action not in ["complete", "incomplete"]:
            return redirect(
                "exam_prep:preparation_lesson",
                lesson_id=lesson.id,
            )

        progress.last_accessed = timezone.now()

        if not progress.started_at:
            progress.started_at = timezone.now()

        if action == "complete":
            progress.completed = True
            progress.completed_at = timezone.now()
        else:
            progress.completed = False
            progress.completed_at = None

        progress.save()

        topic = lesson.topic

        published_lessons = _get_published_lessons(
            topic
        )

        total_lessons = published_lessons.count()

        completed_count = LessonProgress.objects.filter(
            student=student,
            lesson__in=published_lessons,
            completed=True,
        ).count()

        topic_progress, _ = TopicProgress.objects.get_or_create(
            student=student,
            topic=topic,
        )

        if total_lessons > 0 and completed_count == total_lessons:
            topic_progress.status = "completed"
            topic_progress.completed_at = timezone.now()
        else:
            topic_progress.status = "in_progress"
            topic_progress.completed_at = None

        if not topic_progress.started_at:
            topic_progress.started_at = timezone.now()

        topic_progress.last_accessed = timezone.now()

        topic_progress.save()

        return redirect(
            "exam_prep:preparation_lesson",
            lesson_id=lesson.id,
        )

    progress.last_accessed = timezone.now()

    if not progress.started_at:
        progress.started_at = timezone.now()

    progress.save(
        update_fields=[
            "last_accessed",
            "started_at",
        ]
    )

    lessons = list(
        _get_published_lessons(lesson.topic)
    )

    lesson_ids = [
        item.id for item in lessons
    ]

    current_index = lesson_ids.index(lesson.id)

    previous_lesson = (
        lessons[current_index - 1]
        if current_index > 0
        else None
    )

    next_lesson = (
        lessons[current_index + 1]
        if current_index < len(lessons) - 1
        else None
    )

    # Prepare structured lesson sections and comparison tables.
    lesson_sections = []

    for section in lesson.sections.all():
        columns = list(section.columns.all())
        rows_data = []

        for row in section.rows.all():
            cells_by_column = {
                cell.column_id: cell.content
                for cell in row.cells.all()
            }

            rows_data.append({
                "cells": [
                    cells_by_column.get(column.id, "")
                    for column in columns
                ]
            })

        lesson_sections.append({
            "section": section,
            "columns": columns,
            "rows": rows_data,
            "images": list(section.images.all()),
        })

    return render(
        request,
        "exam_prep/preparation_lesson.html",
        {
            "student": student,
            "lesson": lesson,
            "topic": lesson.topic,
            "subject": lesson.topic.syllabus.year_subject.subject,
            "year": lesson.topic.syllabus.year_subject.year,
            "progress": progress,
            "previous_lesson": previous_lesson,
            "next_lesson": next_lesson,
            "lessons": lessons,
            "lesson_sections": lesson_sections,
        },
    )

# ==============================================================
# RESOURCE DETAIL
# ==============================================================

@login_required
def resource_detail(request, resource_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    resource = get_object_or_404(
        ExamResource.objects.select_related(
            "exam",
            "subject",
            "year",
        ),
        id=resource_id,
        published=True,
    )

    # ----------------------------------------------------------
    # CHECK ACCESS TO THE REQUESTED RESOURCE
    # ----------------------------------------------------------

    exam_access = _has_exam_access(
        request,
        resource.exam,
    )

    resource_access = None

    if exam_access.has_access or _resource_is_free(resource):
        allowed = True

    else:
        resource_access = _has_resource_access(
            request,
            resource,
        )
        allowed = resource_access.has_access

    if not allowed:
        return redirect(
            "payments:checkout",
            content_type=ContentType.EXAM_RESOURCE,
            content_id=resource.id,
        )

    # ----------------------------------------------------------
    # RETRIEVE ALL PUBLISHED RESOURCES FOR THIS EXAM,
    # SUBJECT AND YEAR
    # ----------------------------------------------------------

    related_resources = ExamResource.objects.filter(
        exam=resource.exam,
        subject=resource.subject,
        year=resource.year,
        published=True,
    ).select_related(
        "exam",
        "subject",
        "year",
        "year_subject",
        "topic",
    ).order_by(
        "order",
        "title",
    )

    # ----------------------------------------------------------
    # RESOURCE VIEW SELECTION
    # ----------------------------------------------------------

    current_view = request.GET.get(
        "view",
        "overview",
    )

    allowed_views = [
        "overview",
        "questions",
        "solutions",
        "lesson",
        "topic_exercise",
        "video",
        "material",
        "practical",
        "revision",
        "mock_exam",
    ]

    if current_view not in allowed_views:
        current_view = "overview"

    display_resource = resource

    resource_type_by_view = {
        "questions": "past_questions",
        "solutions": "solutions",
        "lesson": "lesson",
        "topic_exercise": "topic_exercise",
        "practical": "practical",
        "revision": "revision",
        "mock_exam": "mock_exam",
    }

    if current_view in resource_type_by_view:
        selected_resource = related_resources.filter(
            resource_type=resource_type_by_view[current_view],
        ).first()

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "video":
        selected_resource = (
            related_resources.exclude(
                video_url="",
            )
            .filter(
                video_url__isnull=False,
            )
            .first()
        )

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "material":
        selected_resource = (
            related_resources.exclude(
                file="",
            )
            .filter(
                file__isnull=False,
            )
            .first()
        )

        if selected_resource:
            display_resource = selected_resource

    # ----------------------------------------------------------
    # CHECK ACCESS TO THE SELECTED RESOURCE
    # ----------------------------------------------------------

    if display_resource.id == resource.id:
        display_resource_access = resource_access

    elif (
        exam_access.has_access
        or _resource_is_free(display_resource)
    ):
        display_resource_access = None

    else:
        display_resource_access = _has_resource_access(
            request,
            display_resource,
        )

        if not display_resource_access.has_access:
            return redirect(
                "payments:checkout",
                content_type=ContentType.EXAM_RESOURCE,
                content_id=display_resource.id,
            )

    # ----------------------------------------------------------
    # RETRIEVE QUESTIONS AND LINKED SOURCE QUESTIONS
    # ----------------------------------------------------------

    questions_queryset = (
        display_resource.questions.filter(
            published=True,
        )
        .select_related(
            "source_question",
            "topic",
        )
        .prefetch_related(
            "choices",
        )
        .order_by(
            "order",
            "question_number",
        )
    )

    question_paginator = Paginator(
        questions_queryset,
        10,
    )

    page_obj = question_paginator.get_page(
        request.GET.get("page", 1)
    )

    questions = page_obj.object_list

    display_questions_exist = (
        question_paginator.count > 0
    )

    solution_questions = questions

    # ----------------------------------------------------------
    # CBT AVAILABILITY
    # ----------------------------------------------------------

    testable = (
        display_resource.resource_type in [
            "past_questions",
            "mock_exam",
        ]
        and display_resource.questions.filter(
            published=True,
            question_type="mcq",
        ).exists()
    )

    # ----------------------------------------------------------
    # CHECK WHICH RESOURCE TYPES EXIST
    # ----------------------------------------------------------

    has_questions = related_resources.filter(
        resource_type="past_questions",
    ).exists()

    has_solutions = related_resources.filter(
        resource_type="solutions",
    ).exists()

    has_lesson = related_resources.filter(
        resource_type="lesson",
    ).exists()

    has_topic_exercise = related_resources.filter(
        resource_type="topic_exercise",
    ).exists()

    has_practical = related_resources.filter(
        resource_type="practical",
    ).exists()

    has_revision = related_resources.filter(
        resource_type="revision",
    ).exists()

    has_mock_exam = related_resources.filter(
        resource_type="mock_exam",
    ).exists()

    has_video = (
        related_resources.exclude(
            video_url="",
        )
        .filter(
            video_url__isnull=False,
        )
        .exists()
    )

    has_material = (
        related_resources.exclude(
            file="",
        )
        .filter(
            file__isnull=False,
        )
        .exists()
    )

    resource_type_availability = {
        "past_questions": has_questions,
        "solutions": has_solutions,
        "lesson": has_lesson,
        "topic_exercise": has_topic_exercise,
        "practical": has_practical,
        "revision": has_revision,
        "mock_exam": has_mock_exam,
        "video": has_video,
        "material": has_material,
    }

    # ----------------------------------------------------------
    # STUDENT AVATAR
    # ----------------------------------------------------------

    avatar_letter = (
        (student.first_name or "").strip()[:1]
        or (student.username or "").strip()[:1]
        or "S"
    ).upper()

    # ----------------------------------------------------------
    # RENDER RESOURCE PAGE
    # ----------------------------------------------------------

    return render(
        request,
        "exam_prep/resource_detail.html",
        {
            "student": student,
            "avatar_letter": avatar_letter,
            "resource": resource,
            "display_resource": display_resource,
            "related_resources": related_resources,
            "current_view": current_view,
            "questions": questions,
            "solution_questions": solution_questions,
            "page_obj": page_obj,
            "paginator": question_paginator,
            "display_questions_exist": display_questions_exist,
            "testable": testable,
            "has_questions": has_questions,
            "has_solutions": has_solutions,
            "has_lesson": has_lesson,
            "has_topic_exercise": has_topic_exercise,
            "has_practical": has_practical,
            "has_revision": has_revision,
            "has_mock_exam": has_mock_exam,
            "has_video": has_video,
            "has_material": has_material,
            "resource_type_availability": resource_type_availability,
            "exam_access": exam_access,
            "resource_access": resource_access,
            "display_resource_access": display_resource_access,
        },
    )


# ==============================================================
# START CBT TEST
# ==============================================================

@login_required
def start_test(request, resource_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    resource = get_object_or_404(
        ExamResource.objects.select_related(
            "exam",
            "subject",
            "year",
        ),
        id=resource_id,
        published=True,
    )

    exam_access = _has_exam_access(
        request,
        resource.exam,
    )

    if not _can_access_resource(
        request,
        resource,
        exam_access,
    ):
        return redirect(
            "payments:checkout",
            content_type=ContentType.EXAM_RESOURCE,
            content_id=resource.id,
        )

    if resource.resource_type not in [
        "past_questions",
        "mock_exam",
    ]:
        return redirect(
            "exam_prep:resource_detail",
            resource_id=resource.id,
        )

    test_settings = getattr(
        resource,
        "test_settings",
        None,
    )

    questions = _get_published_resource_questions(
        resource,
    )

    if test_settings and test_settings.question_limit > 0:
        questions = questions[:test_settings.question_limit]

    questions = list(questions)

    if not questions:
        return redirect(
            "exam_prep:resource_detail",
            resource_id=resource.id,
        )

    attempt = (
        ExamAttempt.objects.filter(
            student=student,
            resource=resource,
            completed=False,
        )
        .order_by("-started_at")
        .first()
    )

    if attempt is None:
        attempt = ExamAttempt.objects.create(
            student=student,
            resource=resource,
            total_marks=sum(
                question.marks
                for question in questions
            ),
        )

    return render(
        request,
        "exam_prep/test.html",
        {
            "student": student,
            "resource": resource,
            "attempt": attempt,
            "questions": questions,
            "test_settings": test_settings,
        },
    )


# ==============================================================
# SUBMIT CBT TEST
# ==============================================================

@login_required
@transaction.atomic
def submit_test(request, attempt_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    attempt = get_object_or_404(
        ExamAttempt.objects.select_related(
            "resource",
            "resource__exam",
            "resource__subject",
            "resource__year",
        ).select_for_update(),
        id=attempt_id,
        student=student,
    )

    exam_access = _has_exam_access(
        request,
        attempt.resource.exam,
    )

    if not _can_access_resource(
        request,
        attempt.resource,
        exam_access,
    ):
        return redirect(
            "payments:checkout",
            content_type=ContentType.EXAM_RESOURCE,
            content_id=attempt.resource.id,
        )

    if attempt.completed:
        return redirect(
            "exam_prep:result",
            attempt_id=attempt.id,
        )

    if request.method != "POST":
        return redirect(
            "exam_prep:start_test",
            resource_id=attempt.resource.id,
        )

    test_settings = getattr(
        attempt.resource,
        "test_settings",
        None,
    )

    questions = _get_published_resource_questions(
        attempt.resource,
    )

    if test_settings and test_settings.question_limit > 0:
        questions = questions[:test_settings.question_limit]

    score = Decimal("0")
    total_marks = Decimal("0")

    for question in questions:
        total_marks += Decimal(str(question.marks))

        selected_choice_id = request.POST.get(
            f"question_{question.id}",
        )

        selected_choice = None

        if selected_choice_id:
            selected_choice = question.choices.filter(
                id=selected_choice_id,
            ).first()

        is_correct = bool(
            selected_choice
            and selected_choice.is_correct
        )

        marks_awarded = (
            Decimal(str(question.marks))
            if is_correct
            else Decimal("0")
        )

        score += marks_awarded

        ExamAnswer.objects.update_or_create(
            attempt=attempt,
            question=question,
            defaults={
                "selected_choice": selected_choice,
                "is_correct": is_correct,
                "marks_awarded": int(marks_awarded),
            },
        )

    percentage = (
        (score / total_marks) * Decimal("100")
        if total_marks > 0
        else Decimal("0")
    )

    percentage = percentage.quantize(
        Decimal("0.01"),
    )

    pass_mark = (
        test_settings.pass_mark
        if test_settings
        else Decimal("50")
    )

    attempt.score = int(score)
    attempt.total_marks = int(total_marks)
    attempt.percentage = percentage
    attempt.passed = percentage >= pass_mark
    attempt.completed = True
    attempt.submitted_at = timezone.now()

    attempt.save(
        update_fields=[
            "score",
            "total_marks",
            "percentage",
            "passed",
            "completed",
            "submitted_at",
        ]
    )

    return redirect(
        "exam_prep:result",
        attempt_id=attempt.id,
    )


# ==============================================================
# CBT RESULT
# ==============================================================

@login_required
def result(request, attempt_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    attempt = get_object_or_404(
        ExamAttempt.objects.select_related(
            "resource",
            "resource__exam",
            "resource__subject",
            "resource__year",
        ),
        id=attempt_id,
        student=student,
    )

    if not attempt.completed:
        return redirect(
            "exam_prep:start_test",
            resource_id=attempt.resource.id,
        )

    answers = (
        attempt.answers.select_related(
            "question",
            "selected_choice",
        )
        .prefetch_related(
            "question__choices",
        )
        .order_by(
            "question__order",
            "question__question_number",
        )
    )

    return render(
        request,
        "exam_prep/result.html",
        {
            "student": student,
            "attempt": attempt,
            "answers": answers,
        },
    )


# ==============================================================
# STUDENT ATTEMPT HISTORY
# ==============================================================

@login_required
def attempt_history(request):
    student = student_only(request)

    if student is None:
        return redirect("/")

    attempts = (
        ExamAttempt.objects.filter(
            student=student,
            completed=True,
        )
        .select_related(
            "resource",
            "resource__exam",
            "resource__subject",
            "resource__year",
        )
        .order_by(
            "-submitted_at",
            "-started_at",
        )
    )

    return render(
        request,
        "exam_prep/history.html",
        {
            "student": student,
            "attempts": attempts,
        },
    )
