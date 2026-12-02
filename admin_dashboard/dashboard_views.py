
from django.shortcuts import render

from accounts.models import User
from assessments.models import Answer, Question, Quiz, QuizAttempt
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


@admin_required
def dashboard(request):
    student_count = User.objects.filter(
        role=User.Role.STUDENT
    ).count()

    education_level_count = EducationLevel.objects.count()
    school_class_count = SchoolClass.objects.count()
    subject_count = Subject.objects.count()
    term_count = Term.objects.count()
    week_count = Week.objects.count()
    lesson_count = Lesson.objects.count()
    course_count = Course.objects.count()
    quiz_count = Quiz.objects.count()
    question_count = Question.objects.count()
    attempt_count = QuizAttempt.objects.count()

    pending_review_count = (
        Answer.objects.filter(reviewed=False)
        .exclude(question__question_type="objective")
        .count()
    )

    total_students = student_count
    total_assessments = attempt_count
    pending_reviews = pending_review_count

    passed_attempts = QuizAttempt.objects.filter(
        passed=True
    ).count()

    context = {
        "student_count": student_count,
        "education_level_count": education_level_count,
        "school_class_count": school_class_count,
        "subject_count": subject_count,
        "term_count": term_count,
        "week_count": week_count,
        "lesson_count": lesson_count,
        "course_count": course_count,
        "quiz_count": quiz_count,
        "question_count": question_count,
        "attempt_count": attempt_count,
        "pending_review_count": pending_review_count,
        "total_students": total_students,
        "total_assessments": total_assessments,
        "pending_reviews": pending_reviews,
        "passed_attempts": passed_attempts,
    }

    return render(
        request,
        "admin_dashboard/dashboard.html",
        context,
    )
