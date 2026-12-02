
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from accounts.models import User
from assessments.models import Question, QuizAttempt
from enrollments.models import Enrollment

from .admin_access import admin_required


# ============================================================
# STUDENTS
# ============================================================

@admin_required
def students(request):
    students_qs = (
        User.objects
        .filter(role=User.Role.STUDENT)
        .select_related("student_profile")
        .order_by("first_name", "last_name", "email")
    )

    context = {
        "students": students_qs,
        "student_count": students_qs.count(),

        # For the stats grid
        "total_students": students_qs.count(),
        "active_students": students_qs.filter(is_active=True).count(),
        "inactive_students": students_qs.filter(is_active=False).count(),

        # For base.html sidebar highlight
        "nav_active": "students",
    }

    return render(
        request,
        "admin_dashboard/students.html",
        context,
    )


@admin_required
def student_detail(request, student_id):
    student = get_object_or_404(
        User.objects.select_related("student_profile"),
        id=student_id,
        role=User.Role.STUDENT,
    )

    profile = getattr(student, "student_profile", None)

    # Student enrollments
    enrollments = Enrollment.objects.none()

    if profile:
        enrollments = (
            Enrollment.objects
            .filter(student=profile)
            .select_related("subject")
            .annotate(
                total_lessons=Count(
                    "lesson_progress",
                    distinct=True,
                ),
                completed_lessons=Count(
                    "lesson_progress",
                    filter=Q(lesson_progress__completed=True),
                    distinct=True,
                ),
            )
            .order_by("-enrolled_at")
        )

    # Assessment attempts
    attempts = (
        QuizAttempt.objects
        .filter(student=student)
        .select_related("quiz")
        .order_by("-started_at")
    )

    # Attempts containing unreviewed theory or practical answers
    pending_reviews = (
        QuizAttempt.objects
        .filter(
            student=student,
            answers__question__question_type__in=[
                Question.QuestionType.THEORY,
                Question.QuestionType.PRACTICAL,
            ],
            answers__reviewed=False,
        )
        .distinct()
        .count()
    )

    enrollment_count = enrollments.count()
    assessment_count = attempts.count()

    completed_lessons_count = sum(
        enrollment.completed_lessons
        for enrollment in enrollments
    )

    context = {
        "student": student,
        "profile": profile,
        "enrollments": enrollments,
        "enrollment_count": enrollment_count,
        "attempts": attempts,
        "assessment_count": assessment_count,
        "completed_lessons_count": completed_lessons_count,
        "pending_reviews": pending_reviews,
    }

    return render(
        request,
        "admin_dashboard/student_detail.html",
        context,
    )
