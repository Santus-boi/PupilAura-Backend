
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from assessments.models import Answer
from exam_prep.models import Exam, ExamSubject, ExamYear

from .admin_access import admin_required
from .forms import ExamForm, ExamSubjectForm, ExamYearForm


# ============================================================
# EXAMS
# ============================================================

@admin_required
def exams(request):
    exams = Exam.objects.all().order_by("order", "name")

    context = {
        "exams": exams,
        "exam_count": exams.count(),
        "published_exams": exams.filter(published=True).count(),
        "unpublished_exams": exams.filter(published=False).count(),
    }

    return render(
        request,
        "admin_dashboard/exams.html",
        context,
    )


@admin_required
def exam_create(request):
    if request.method == "POST":
        form = ExamForm(request.POST)

        if form.is_valid():
            exam = form.save()

            messages.success(
                request,
                f'Exam "{exam.name}" was created successfully.',
            )

            return redirect("admin_dashboard:exams")
    else:
        form = ExamForm()

    return render(
        request,
        "admin_dashboard/exam_form.html",
        {
            "form": form,
            "page_title": "Create Examination",
            "page_subtitle": (
                "Add a new examination to PupilAura Exam Preparation."
            ),
            "form_action": "Create Examination",
            "is_edit": False,
        },
    )


@admin_required
def exam_detail(request, exam_id):
    exam = get_object_or_404(
        Exam,
        id=exam_id,
    )

    subjects = exam.subjects.all().order_by(
        "order",
        "name",
    )

    years = exam.years.all().order_by(
        "-year",
        "order",
    )

    resources = exam.resources.select_related(
        "subject",
        "year",
    ).order_by(
        "order",
        "title",
    )

    context = {
        "exam": exam,
        "subjects": subjects,
        "years": years,
        "resources": resources,
        "subject_count": subjects.count(),
        "year_count": years.count(),
        "resource_count": resources.count(),
    }

    return render(
        request,
        "admin_dashboard/exam_detail.html",
        context,
    )


@admin_required
def exam_edit(request, exam_id):
    exam = get_object_or_404(
        Exam,
        id=exam_id,
    )

    if request.method == "POST":
        form = ExamForm(
            request.POST,
            instance=exam,
        )

        if form.is_valid():
            exam = form.save()

            messages.success(
                request,
                f'Exam "{exam.name}" was updated successfully.',
            )

            return redirect(
                "admin_dashboard:exam_detail",
                exam_id=exam.id,
            )
    else:
        form = ExamForm(instance=exam)

    return render(
        request,
        "admin_dashboard/exam_form.html",
        {
            "form": form,
            "exam": exam,
            "page_title": "Edit Examination",
            "page_subtitle": f"Update the settings for {exam.name}.",
            "form_action": "Save Changes",
            "is_edit": True,
        },
    )


@admin_required
def exam_delete(request, exam_id):
    exam = get_object_or_404(
        Exam,
        id=exam_id,
    )

    if request.method == "POST":
        exam_name = exam.name

        exam.delete()

        messages.success(
            request,
            f'Exam "{exam_name}" was deleted successfully.',
        )

        return redirect("admin_dashboard:exams")

    return redirect(
        "admin_dashboard:exam_detail",
        exam_id=exam.id,
    )


# ============================================================
# EXAM SUBJECTS
# ============================================================

@admin_required
def exam_subjects(request, exam_id):
    exam = get_object_or_404(
        Exam,
        id=exam_id,
    )

    subjects = (
        ExamSubject.objects
        .filter(exam=exam)
        .order_by("order", "name")
    )

    context = {
        "exam": exam,
        "subjects": subjects,
        "subject_count": subjects.count(),
        "published_subjects": subjects.filter(
            published=True,
        ).count(),
        "unpublished_subjects": subjects.filter(
            published=False,
        ).count(),
        "nav_active": "exams",
        "pending_reviews": (
            Answer.objects
            .filter(reviewed=False)
            .exclude(question__question_type="objective")
            .count()
        ),
    }

    return render(
        request,
        "admin_dashboard/exam_subjects.html",
        context,
    )


@admin_required
def exam_subject_create(request, exam_id):
    exam = get_object_or_404(
        Exam,
        id=exam_id,
    )

    if request.method == "POST":
        form = ExamSubjectForm(request.POST)

        if form.is_valid():
            subject = form.save(commit=False)
            subject.exam = exam
            subject.save()

            messages.success(
                request,
                f'Subject "{subject.name}" was created successfully.',
            )

            return redirect(
                "admin_dashboard:exam_subjects",
                exam_id=exam.id,
            )
    else:
        form = ExamSubjectForm(
            initial={
                "exam": exam,
            }
        )

    return render(
        request,
        "admin_dashboard/exam_subject_form.html",
        {
            "form": form,
            "exam": exam,
            "page_title": "Create Exam Subject",
            "page_subtitle": f"Add a subject to {exam.name}.",
            "form_action": "Create Subject",
            "is_edit": False,
        },
    )


@admin_required
def exam_subject_detail(request, subject_id):
    subject = get_object_or_404(
        ExamSubject.objects.select_related("exam"),
        id=subject_id,
    )

    resources = subject.resources.select_related(
        "exam",
        "year",
    ).order_by(
        "order",
        "title",
    )

    context = {
        "subject": subject,
        "exam": subject.exam,
        "resources": resources,
        "resource_count": resources.count(),
    }

    return render(
        request,
        "admin_dashboard/exam_subject_detail.html",
        context,
    )


@admin_required
def exam_subject_edit(request, subject_id):
    subject = get_object_or_404(
        ExamSubject.objects.select_related("exam"),
        id=subject_id,
    )

    if request.method == "POST":
        form = ExamSubjectForm(
            request.POST,
            instance=subject,
        )

        if form.is_valid():
            subject = form.save()

            messages.success(
                request,
                f'Subject "{subject.name}" was updated successfully.',
            )

            return redirect(
                "admin_dashboard:exam_subject_detail",
                subject_id=subject.id,
            )
    else:
        form = ExamSubjectForm(instance=subject)

    return render(
        request,
        "admin_dashboard/exam_subject_form.html",
        {
            "form": form,
            "exam": subject.exam,
            "subject": subject,
            "page_title": "Edit Exam Subject",
            "page_subtitle": f"Update the settings for {subject.name}.",
            "form_action": "Save Changes",
            "is_edit": True,
        },
    )


@admin_required
def exam_subject_delete(request, subject_id):
    subject = get_object_or_404(
        ExamSubject.objects.select_related("exam"),
        id=subject_id,
    )

    exam_id = subject.exam.id
    subject_name = subject.name

    if request.method == "POST":
        subject.delete()

        messages.success(
            request,
            f'Subject "{subject_name}" was deleted successfully.',
        )

        return redirect(
            "admin_dashboard:exam_subjects",
            exam_id=exam_id,
        )

    return redirect(
        "admin_dashboard:exam_subject_detail",
        subject_id=subject.id,
    )


# ============================================================
# EXAM YEARS
# ============================================================

@admin_required
def exam_years(request, exam_id):
    exam = get_object_or_404(
        Exam,
        id=exam_id,
    )

    years = exam.years.all().order_by(
        "-year",
        "order",
    )

    context = {
        "exam": exam,
        "years": years,
        "year_count": years.count(),
        "published_years": years.filter(
            published=True,
        ).count(),
        "unpublished_years": years.filter(
            published=False,
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/exam_years.html",
        context,
    )


@admin_required
def exam_year_create(request, exam_id):
    exam = get_object_or_404(
        Exam,
        id=exam_id,
    )

    if request.method == "POST":
        form = ExamYearForm(request.POST)

        if form.is_valid():
            exam_year = form.save(commit=False)
            exam_year.exam = exam
            exam_year.save()

            messages.success(
                request,
                f"Exam year {exam_year.year} was created successfully.",
            )

            return redirect(
                "admin_dashboard:exam_years",
                exam_id=exam.id,
            )
    else:
        form = ExamYearForm(
            initial={"exam": exam},
        )

    return render(
        request,
        "admin_dashboard/exam_year_form.html",
        {
            "form": form,
            "exam": exam,
            "page_title": "Create Exam Year",
            "page_subtitle": f"Add an exam year to {exam.name}.",
            "form_action": "Create Year",
            "is_edit": False,
        },
    )


@admin_required
def exam_year_detail(request, year_id):
    exam_year = get_object_or_404(
        ExamYear.objects.select_related("exam"),
        id=year_id,
    )

    resources = exam_year.resources.select_related(
        "exam",
        "subject",
    ).order_by(
        "order",
        "title",
    )

    context = {
        "exam_year": exam_year,
        "exam": exam_year.exam,
        "resources": resources,
        "resource_count": resources.count(),
        "published_resource_count": resources.filter(
            published=True,
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/exam_year_detail.html",
        context,
    )


@admin_required
def exam_year_edit(request, year_id):
    exam_year = get_object_or_404(
        ExamYear.objects.select_related("exam"),
        id=year_id,
    )

    if request.method == "POST":
        form = ExamYearForm(
            request.POST,
            instance=exam_year,
        )

        if form.is_valid():
            exam_year = form.save()

            messages.success(
                request,
                f"Exam year {exam_year.year} was updated successfully.",
            )

            return redirect(
                "admin_dashboard:exam_year_detail",
                year_id=exam_year.id,
            )
    else:
        form = ExamYearForm(instance=exam_year)

    return render(
        request,
        "admin_dashboard/exam_year_form.html",
        {
            "form": form,
            "exam": exam_year.exam,
            "exam_year": exam_year,
            "page_title": "Edit Exam Year",
            "page_subtitle": f"Update the settings for {exam_year.year}.",
            "form_action": "Save Changes",
            "is_edit": True,
        },
    )


@admin_required
def exam_year_delete(request, year_id):
    exam_year = get_object_or_404(
        ExamYear.objects.select_related("exam"),
        id=year_id,
    )

    if request.method == "POST":
        exam_id = exam_year.exam_id
        year = exam_year.year

        exam_year.delete()

        messages.success(
            request,
            f"Exam year {year} and its associated resources were deleted.",
        )

        return redirect(
            "admin_dashboard:exam_years",
            exam_id=exam_id,
        )

    return redirect(
        "admin_dashboard:exam_year_detail",
        year_id=exam_year.id,
    )
