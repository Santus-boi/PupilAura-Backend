
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User
from exam_prep.models import Exam, ExamResource

from .forms import ExamResourceForm


# ============================================================
# ADMIN ACCESS
# ============================================================

def admin_required(view_func):
    """
    Allow authenticated administrators, staff and superusers.
    """

    @login_required
    def wrapped_view(request, *args, **kwargs):
        user = request.user

        if (
            getattr(user, "role", None) == User.Role.ADMIN
            or user.is_staff
            or user.is_superuser
        ):
            return view_func(request, *args, **kwargs)

        messages.error(
            request,
            "You do not have permission to access the PupilAura Admin Dashboard.",
        )

        return render(
            request,
            "admin_dashboard/access_denied.html",
            status=403,
        )

    return wrapped_view


# ============================================================
# EXAM RESOURCE LIST
# ============================================================

@admin_required
def exam_resources(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    resources = exam.resources.select_related(
        "subject",
        "year",
    ).order_by(
        "order",
        "title",
    )

    context = {
        "exam": exam,
        "resources": resources,
        "resource_count": resources.count(),
        "published_resources": resources.filter(
            published=True,
        ).count(),
        "unpublished_resources": resources.filter(
            published=False,
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/exam_resources.html",
        context,
    )


# ============================================================
# CREATE EXAM RESOURCE
# ============================================================

@admin_required
def exam_resource_create(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)

    if request.method == "POST":
        form = ExamResourceForm(
            request.POST,
            request.FILES,
        )
    else:
        form = ExamResourceForm(
            initial={"exam": exam},
        )

    # Lock this resource to the examination in the URL.
    form.fields["exam"].queryset = Exam.objects.filter(
        id=exam.id,
    )
    form.fields["exam"].initial = exam
    form.fields["exam"].disabled = True

    # Resource classification only.
    # Content is managed separately after resource creation.
    form.fields.pop("content", None)

    form.fields["subject"].queryset = exam.subjects.all()
    form.fields["year"].queryset = exam.years.all()

    if request.method == "POST" and form.is_valid():
        resource = form.save(commit=False)
        resource.exam = exam

        try:
            with transaction.atomic():
                resource.full_clean()
                resource.save()

        except ValidationError as exc:
            if hasattr(exc, "message_dict"):
                for field, errors in exc.message_dict.items():
                    for error in errors:
                        if field in form.fields:
                            form.add_error(field, error)
                        else:
                            form.add_error(None, error)
            else:
                form.add_error(None, exc)

        else:
            messages.success(
                request,
                f'Resource "{resource.title}" was created successfully. '
                "You can now add its questions or learning content.",
            )

            return redirect(
                "admin_dashboard:exam_resource_detail",
                resource_id=resource.id,
            )

    return render(
        request,
        "admin_dashboard/exam_resource_form.html",
        {
            "form": form,
            "exam": exam,
            "page_title": "Create Exam Resource",
            "page_subtitle": (
                f"Create a resource classification for {exam.name}. "
                "You will add its content separately."
            ),
            "form_action": "Create Resource",
            "is_edit": False,
            "selected_resource_type": (
                request.POST.get("resource_type", "")
                if request.method == "POST"
                else ""
            ),
            "content_form": None,
            "content_forms": {},
        },
    )


# ============================================================
# EXAM RESOURCE DETAIL
# ============================================================

@admin_required
def exam_resource_detail(request, resource_id):
    resource = get_object_or_404(
        ExamResource.objects.select_related(
            "exam",
            "subject",
            "year",
        ).prefetch_related("questions"),
        id=resource_id,
    )

    questions = resource.questions.prefetch_related(
        "choices",
        "source_question",
    ).order_by(
        "order",
        "question_number",
    )

    context = {
        "resource": resource,
        "exam": resource.exam,
        "questions": questions,
        "question_count": questions.count(),
    }

    return render(
        request,
        "admin_dashboard/exam_resource_detail.html",
        context,
    )


# ============================================================
# EDIT EXAM RESOURCE
# ============================================================

@admin_required
def exam_resource_edit(request, resource_id):
    resource = get_object_or_404(
        ExamResource.objects.select_related(
            "exam",
            "subject",
            "year",
        ),
        id=resource_id,
    )

    exam = resource.exam

    if request.method == "POST":
        form = ExamResourceForm(
            request.POST,
            request.FILES,
            instance=resource,
        )
    else:
        form = ExamResourceForm(
            instance=resource,
        )

    # Keep the resource attached to its original examination.
    form.fields["exam"].queryset = Exam.objects.filter(
        id=exam.id,
    )
    form.fields["exam"].initial = exam
    form.fields["exam"].disabled = True

    # Content and structured content must not be overwritten
    # when editing resource classification.
    form.fields.pop("content", None)

    form.fields["subject"].queryset = exam.subjects.all()
    form.fields["year"].queryset = exam.years.all()

    if request.method == "POST" and form.is_valid():
        updated_resource = form.save(commit=False)
        updated_resource.exam = exam

        try:
            with transaction.atomic():
                updated_resource.full_clean()
                updated_resource.save()

        except ValidationError as exc:
            if hasattr(exc, "message_dict"):
                for field, errors in exc.message_dict.items():
                    for error in errors:
                        if field in form.fields:
                            form.add_error(field, error)
                        else:
                            form.add_error(None, error)
            else:
                form.add_error(None, exc)

        else:
            messages.success(
                request,
                f'Resource "{updated_resource.title}" was updated successfully.',
            )

            return redirect(
                "admin_dashboard:exam_resource_detail",
                resource_id=updated_resource.id,
            )

    return render(
        request,
        "admin_dashboard/exam_resource_form.html",
        {
            "form": form,
            "exam": exam,
            "resource": resource,
            "page_title": "Edit Exam Resource",
            "page_subtitle": (
                f"Update the classification and details for {resource.title}."
            ),
            "form_action": "Save Changes",
            "is_edit": True,
            "selected_resource_type": resource.resource_type,
            "content_form": None,
            "content_forms": {},
        },
    )


# ============================================================
# DELETE EXAM RESOURCE
# ============================================================

@admin_required
def exam_resource_delete(request, resource_id):
    resource = get_object_or_404(
        ExamResource.objects.select_related("exam"),
        id=resource_id,
    )

    if request.method == "POST":
        exam_id = resource.exam_id
        title = resource.title

        resource.delete()

        messages.success(
            request,
            f'Resource "{title}" was deleted successfully.',
        )

        return redirect(
            "admin_dashboard:exam_resources",
            exam_id=exam_id,
        )

    return redirect(
        "admin_dashboard:exam_resource_detail",
        resource_id=resource.id,
    )
