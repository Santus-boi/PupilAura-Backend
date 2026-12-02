
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from assessments.models import Answer, QuizAttempt

from .admin_access import admin_required


# ============================================================
# ASSESSMENT ATTEMPTS
# ============================================================

@admin_required
def assessment_attempts(request):
    attempts = (
        QuizAttempt.objects
        .select_related("student", "quiz")
        .order_by("-started_at")
    )

    pending_answers = (
        Answer.objects
        .filter(reviewed=False)
        .exclude(question__question_type="objective")
    )

    context = {
        "attempts": attempts,

        # Stats for the cards
        "total_attempts": attempts.count(),
        "passed_attempts": attempts.filter(passed=True).count(),
        "failed_attempts": attempts.filter(passed=False).count(),
        "pending_reviews": pending_answers.count(),

        # Sidebar highlight
        "nav_active": "assessments",
    }

    return render(
        request,
        "admin_dashboard/assessment_attempts.html",
        context,
    )


@admin_required
def attempt_detail(request, attempt_id):
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related("student", "quiz"),
        id=attempt_id,
    )

    answers = (
        Answer.objects
        .filter(attempt=attempt)
        .select_related("question", "selected_choice", "reviewed_by")
        .order_by("question__order", "id")
    )

    objective_answers = answers.filter(
        question__question_type="objective"
    ).count()

    theory_answers = answers.filter(
        question__question_type="theory"
    ).count()

    practical_answers = answers.filter(
        question__question_type="practical"
    ).count()

    pending_manual_reviews = (
        answers
        .filter(reviewed=False)
        .exclude(question__question_type="objective")
        .count()
    )

    context = {
        "attempt": attempt,
        "answers": answers,

        # For the summary cards
        "objective_answers": objective_answers,
        "theory_answers": theory_answers,
        "practical_answers": practical_answers,
        "pending_manual_reviews": pending_manual_reviews,

        # Sidebar highlight
        "nav_active": "assessments",
    }

    return render(
        request,
        "admin_dashboard/attempt_detail.html",
        context,
    )


@admin_required
def pending_reviews(request):
    answers = (
        Answer.objects
        .filter(
            reviewed=False
        )
        .exclude(
            question__question_type="objective"
        )
        .select_related(
            "attempt",
            "attempt__student",
            "attempt__quiz",
            "question",
        )
        .order_by(
            "attempt__started_at",
            "question__order",
        )
    )

    return render(
        request,
        "admin_dashboard/pending_reviews.html",
        {
            "answers": answers,
        },
    )


@admin_required
def review_attempt(request, attempt_id):
    attempt = get_object_or_404(
        QuizAttempt.objects.select_related(
            "student",
            "quiz",
        ),
        id=attempt_id,
    )

    answers = list(
        Answer.objects
        .filter(attempt=attempt)
        .select_related(
            "question",
            "selected_choice",
        )
        .order_by(
            "question__order",
            "id",
        )
    )

    if request.method == "POST":
        try:
            with transaction.atomic():
                total_score = 0.0

                for answer in answers:
                    points_field = f"points_{answer.id}"
                    feedback_field = f"feedback_{answer.id}"
                    correct_field = f"correct_{answer.id}"

                    raw_points = (
                        request.POST
                        .get(points_field, "")
                        .strip()
                    )

                    feedback = (
                        request.POST
                        .get(feedback_field, "")
                        .strip()
                    )

                    is_correct = (
                        request.POST.get(correct_field) == "on"
                    )

                    if raw_points == "":
                        points = 0.0
                    else:
                        points = float(raw_points)

                    max_points = float(
                        answer.question.points or 0
                    )

                    if points < 0:
                        points = 0.0

                    if points > max_points:
                        points = max_points

                    answer.points_earned = points
                    answer.feedback = feedback
                    answer.is_correct = is_correct
                    answer.reviewed = True
                    answer.reviewed_at = timezone.now()
                    answer.reviewed_by = request.user

                    answer.save(
                        update_fields=[
                            "points_earned",
                            "feedback",
                            "is_correct",
                            "reviewed",
                            "reviewed_at",
                            "reviewed_by",
                        ]
                    )

                    total_score += points

                total_possible = sum(
                    float(answer.question.points or 0)
                    for answer in answers
                )

                attempt.score = total_score

                if total_possible > 0:
                    attempt.percentage = (
                        total_score / total_possible
                    ) * 100
                else:
                    attempt.percentage = 0

                pass_mark = float(
                    attempt.quiz.pass_mark or 0
                )

                attempt.passed = (
                    attempt.percentage >= pass_mark
                )

                attempt.save(
                    update_fields=[
                        "score",
                        "percentage",
                        "passed",
                    ]
                )

            messages.success(
                request,
                "Attempt reviewed and result updated successfully.",
            )

            return redirect(
                "admin_dashboard:attempt_detail",
                attempt_id=attempt.id,
            )

        except (
            ValueError,
            IntegrityError,
        ) as exc:
            messages.error(
                request,
                f"Unable to save the review: {exc}",
            )

    return render(
        request,
        "admin_dashboard/review_attempt.html",
        {
            "attempt": attempt,
            "answers": answers,
        },
    )
