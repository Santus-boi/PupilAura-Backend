
from decimal import Decimal

from django.contrib.auth.decorators import login_required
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
    ExamTestSettings,
    ExamAttempt,
    ExamAnswer,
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
    """
    Annotate each resource with:
        has_access
        is_free
        via_exam
        via_resource
    """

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
    """
    Check whether a student can access a resource.
    Exam purchase, free resources and individual purchases are supported.
    """

    if exam_access is None:
        exam_access = _has_exam_access(request, resource.exam)

    if exam_access.has_access:
        return True

    if _resource_is_free(resource):
        return True

    return _has_resource_access(request, resource).has_access


def _get_published_resource_questions(resource):
    return (
        resource.questions.filter(
            published=True,
            question_type="mcq",
        )
        .prefetch_related("choices")
        .order_by("order", "question_number")
    )


def _get_lesson_context(year, subject):
    """
    Load the published syllabus structure for a specific
    exam year and subject.

    Structure:
        ExamYear
            ExamYearSubject
                ExamSyllabus
                    SyllabusTopic
                        TopicLesson
    """

    year_subject = (
        ExamYearSubject.objects.filter(
            year=year,
            subject=subject,
            published=True,
        )
        .select_related("year", "subject")
        .first()
    )

    syllabus = None
    syllabus_topics = []

    if not year_subject:
        return {
            "year_subject": None,
            "syllabus": None,
            "syllabus_topics": [],
        }

    syllabus = (
        ExamSyllabus.objects.filter(
            year_subject=year_subject,
            published=True,
        )
        .first()
    )

    if not syllabus:
        return {
            "year_subject": year_subject,
            "syllabus": None,
            "syllabus_topics": [],
        }

    syllabus_topics = list(
        SyllabusTopic.objects.filter(
            syllabus=syllabus,
            published=True,
        )
        .order_by("order", "title")
    )

    lessons = (
        TopicLesson.objects.filter(
            topic__in=syllabus_topics,
            published=True,
        )
        .order_by("order", "title")
    )

    lessons_by_topic = {}

    for lesson in lessons:
        lessons_by_topic.setdefault(
            lesson.topic_id,
            [],
        ).append(lesson)

    for topic in syllabus_topics:
        topic.published_lessons = lessons_by_topic.get(
            topic.id,
            [],
        )

    return {
        "year_subject": year_subject,
        "syllabus": syllabus,
        "syllabus_topics": syllabus_topics,
    }


# ==============================================================
# EXAM HOME
# ==============================================================

@login_required
def exam_home(request):
    student = student_only(request)

    if student is None:
        return redirect("/")

    exams = (
        Exam.objects.filter(published=True)
        .order_by("order", "name")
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

@login_required
def exam_detail(request, exam_id):
    student = student_only(request)

    if student is None:
        return redirect("/")

    exam = get_object_or_404(
        Exam,
        id=exam_id,
        published=True,
    )

    exam_access = _has_exam_access(request, exam)
    exam_free = _exam_is_free(exam)

    subjects = (
        ExamSubject.objects.filter(
            exam=exam,
            published=True,
        )
        .order_by("order", "name")
    )

    return render(
        request,
        "exam_prep/exam_detail.html",
        {
            "student": student,
            "exam": exam,
            "subjects": subjects,
            "exam_access": exam_access,
            "exam_free": exam_free,
        },
    )


# ==============================================================
# SUBJECT DETAIL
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
    )

    exam_access = _has_exam_access(request, subject.exam)
    exam_free = _exam_is_free(subject.exam)

    years = (
        ExamYear.objects.filter(
            exam=subject.exam,
            published=True,
        )
        .order_by("-year")
    )

    return render(
        request,
        "exam_prep/subject_detail.html",
        {
            "student": student,
            "subject": subject,
            "years": years,
            "exam_access": exam_access,
            "exam_free": exam_free,
        },
    )


# ==============================================================
# YEAR DETAIL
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
    )

    year = get_object_or_404(
        ExamYear,
        id=year_id,
        exam=subject.exam,
        published=True,
    )

    exam_access = _has_exam_access(request, subject.exam)
    exam_free = _exam_is_free(subject.exam)

    # Existing legacy resources are preserved.
    resources = list(
        ExamResource.objects.filter(
            exam=subject.exam,
            subject=subject,
            year=year,
            published=True,
        )
        .order_by("order", "title")
    )

    _attach_resource_access(
        request,
        resources,
        exam_access,
    )

    # New syllabus structure.
    syllabus_context = _get_lesson_context(
        year,
        subject,
    )

    context = {
        "student": student,
        "subject": subject,
        "year": year,
        "resources": resources,
        "exam_access": exam_access,
        "exam_free": exam_free,
    }

    context.update(syllabus_context)

    return render(
        request,
        "exam_prep/year_detail.html",
        context,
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
    # CHECK ACCESS TO REQUESTED RESOURCE
    # ----------------------------------------------------------

    exam_access = _has_exam_access(
        request,
        resource.exam,
    )

    resource_is_free = _resource_is_free(resource)

    if exam_access.has_access or resource_is_free:
        allowed = True
        resource_access = None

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
    # RELATED RESOURCES
    # ----------------------------------------------------------

    related_resources = (
        ExamResource.objects.filter(
            exam=resource.exam,
            subject=resource.subject,
            year=resource.year,
            published=True,
        )
        .order_by("order", "title")
    )

    current_view = request.GET.get(
        "view",
        "overview",
    )

    allowed_views = [
        "overview",
        "questions",
        "solutions",
        "lesson",
        "video",
        "material",
        "practical",
        "revision",
        "mock_exam",
    ]

    if current_view not in allowed_views:
        current_view = "overview"

    display_resource = resource

    # ----------------------------------------------------------
    # SELECT RESOURCE FOR REQUESTED TAB
    # ----------------------------------------------------------

    if current_view == "questions":
        selected_resource = related_resources.filter(
            resource_type="past_questions",
        ).first()

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "solutions":
        selected_resource = related_resources.filter(
            resource_type="solutions",
        ).first()

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "lesson":
        selected_resource = related_resources.filter(
            resource_type="lesson",
        ).first()

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "video":
        selected_resource = (
            related_resources.exclude(video_url="")
            .filter(video_url__isnull=False)
            .first()
        )

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "material":
        selected_resource = (
            related_resources.exclude(file="")
            .filter(file__isnull=False)
            .first()
        )

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "practical":
        selected_resource = related_resources.filter(
            resource_type="practical",
        ).first()

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "revision":
        selected_resource = related_resources.filter(
            resource_type="revision",
        ).first()

        if selected_resource:
            display_resource = selected_resource

    elif current_view == "mock_exam":
        selected_resource = related_resources.filter(
            resource_type="mock_exam",
        ).first()

        if selected_resource:
            display_resource = selected_resource

    # ----------------------------------------------------------
    # CHECK ACCESS TO SELECTED RELATED RESOURCE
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
    # LOAD QUESTIONS
    # ----------------------------------------------------------

    questions = (
        display_resource.questions.filter(
            published=True,
        )
        .prefetch_related("choices")
        .order_by("order", "question_number")
    )

    display_questions_exist = questions.exists()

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
    # AVAILABLE CONTENT TABS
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
        related_resources.exclude(video_url="")
        .filter(video_url__isnull=False)
        .exists()
    )

    has_material = (
        related_resources.exclude(file="")
        .filter(file__isnull=False)
        .exists()
    )

    # ----------------------------------------------------------
    # STUDENT AVATAR
    # ----------------------------------------------------------

    avatar_letter = (
        (student.first_name or "").strip()[:1]
        or (student.username or "").strip()[:1]
        or "S"
    ).upper()

    # ----------------------------------------------------------
    # RENDER
    # ----------------------------------------------------------

    return render(
        request,
        "exam_prep/resource_detail.html",
        {
            "student": student,
            "avatar_letter": avatar_letter,
            "resource": resource,
            "display_resource": display_resource,
            "questions": questions,
            "display_questions_exist": display_questions_exist,
            "testable": testable,
            "related_resources": related_resources,
            "current_view": current_view,
            "has_questions": has_questions,
            "has_solutions": has_solutions,
            "has_lesson": has_lesson,
            "has_practical": has_practical,
            "has_revision": has_revision,
            "has_mock_exam": has_mock_exam,
            "has_video": has_video,
            "has_material": has_material,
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

    settings = getattr(
        resource,
        "test_settings",
        None,
    )

    questions = _get_published_resource_questions(
        resource,
    )

    if settings and settings.question_limit > 0:
        questions = questions[:settings.question_limit]

    questions = list(questions)

    if not questions:
        return redirect(
            "exam_prep:resource_detail",
            resource_id=resource.id,
        )

    # Avoid creating a new attempt when the student refreshes
    # the test page and already has an unfinished attempt.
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
            "test_settings": settings,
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

    settings = getattr(
        attempt.resource,
        "test_settings",
        None,
    )

    questions = _get_published_resource_questions(
        attempt.resource,
    )

    if settings and settings.question_limit > 0:
        questions = questions[:settings.question_limit]

    score = Decimal("0")
    total_marks = Decimal("0")

    for question in questions:
        total_marks += question.marks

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

        if (
            selected_choice
            and not is_correct
            and settings
            and settings.negative_marking
        ):
            marks_awarded = -Decimal(
                str(settings.negative_mark_value)
            )

        score += marks_awarded

        ExamAnswer.objects.update_or_create(
            attempt=attempt,
            question=question,
            defaults={
                "selected_choice": selected_choice,
                "is_correct": is_correct,
                "marks_awarded": marks_awarded,
            },
        )

    if total_marks > 0:
        percentage = (
            score / total_marks
        ) * Decimal("100")
    else:
        percentage = Decimal("0")

    percentage = percentage.quantize(
        Decimal("0.01"),
    )

    pass_mark = (
        settings.pass_mark
        if settings
        else Decimal("50")
    )

    attempt.score = score
    attempt.total_marks = total_marks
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
        .prefetch_related("question__choices")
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
