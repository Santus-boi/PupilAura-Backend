"""Custom admin views for Exam Practice question and answer management."""

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.forms import inlineformset_factory
from django.shortcuts import get_object_or_404, redirect, render

from exam_prep.models import (
    ExamChoice,
    ExamQuestion,
    ExamResource,
)

from .admin_access import admin_required
from .forms import (
    ExamChoiceForm,
    ExamQuestionForm,
)


def get_exam_question_source_queryset(resource):
    """
    Only allow a Solutions resource to reference questions from
    a Past Questions resource belonging to the same exam,
    subject, and year.
    """

    if resource.resource_type != "solutions":
        return ExamQuestion.objects.none()

    queryset = ExamQuestion.objects.filter(
        resource__resource_type="past_questions",
        resource__exam_id=resource.exam_id,
        resource__subject_id=resource.subject_id,
    )

    if resource.year_id:
        queryset = queryset.filter(
            resource__year_id=resource.year_id,
        )

    return queryset.select_related(
        "resource",
        "resource__exam",
        "resource__subject",
        "resource__year",
    ).order_by(
        "resource__year__year",
        "question_number",
    )


def configure_exam_question_form(form, resource):
    """
    Lock the question to its parent resource and configure
    the optional source-question field when that field exists.
    """

    form.fields["resource"].queryset = ExamResource.objects.filter(
        id=resource.id,
    )
    form.fields["resource"].initial = resource
    form.fields["resource"].disabled = True

    if "source_question" in form.fields:
        form.fields["source_question"].queryset = (
            get_exam_question_source_queryset(resource)
        )

        if resource.resource_type != "solutions":
            form.fields["source_question"].required = False
            form.fields["source_question"].help_text = (
                "Source-question linking is only available for Solutions resources."
            )
        else:
            form.fields["source_question"].help_text = (
                "Optionally link this solution to the corresponding "
                "question in a Past Questions resource."
            )


def get_exam_choice_formset(extra=0):
    """
    Build an inline formset for managing all answer choices
    directly inside the question create/edit page.

    The template uses the prefix 'choices'.
    """

    return inlineformset_factory(
        ExamQuestion,
        ExamChoice,
        form=ExamChoiceForm,
        extra=extra,
        can_delete=True,
        max_num=20,
        validate_max=True,
    )


def validate_exam_question_choices(choice_formset):
    """
    Validate MCQ answer choices.

    An MCQ must have:
    - At least four non-empty choices.
    - Exactly one correct answer.
    """

    active_choices = []

    for choice_form in choice_formset.forms:
        if not hasattr(choice_form, "cleaned_data"):
            continue

        cleaned_data = choice_form.cleaned_data

        if not cleaned_data:
            continue

        if cleaned_data.get("DELETE"):
            continue

        choice_text = (cleaned_data.get("text") or "").strip()

        if not choice_text:
            continue

        active_choices.append(cleaned_data)

    if len(active_choices) < 4:
        choice_formset._non_form_errors = (
            choice_formset.error_class([
                "A multiple-choice question must have at least four answer choices."
            ])
        )
        return False

    correct_count = sum(
        1 for choice in active_choices
        if choice.get("is_correct")
    )

    if correct_count != 1:
        choice_formset._non_form_errors = (
            choice_formset.error_class([
                "Select exactly one correct answer for this question."
            ])
        )
        return False

    return True


def save_exam_question_choices(question, choice_formset):
    """
    Save the submitted choices for an MCQ.

    Existing choices marked for deletion are removed.
    New and edited choices are saved with the question.
    """

    deleted_objects = getattr(
        choice_formset,
        "deleted_objects",
        [],
    )

    for deleted_choice in deleted_objects:
        deleted_choice.delete()

    saved_choices = choice_formset.save(commit=False)

    for index, choice in enumerate(saved_choices, start=1):
        choice.question = question
        choice.order = index
        choice.save()

    choice_formset.save_m2m()


@admin_required
def exam_questions(request, resource_id):
    resource = get_object_or_404(
        ExamResource.objects.select_related(
            "exam",
            "subject",
            "year",
        ),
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
        "published_questions": questions.filter(
            published=True,
        ).count(),
        "unpublished_questions": questions.filter(
            published=False,
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/exam_questions.html",
        context,
    )


@admin_required
def exam_question_create(request, resource_id):
    resource = get_object_or_404(
        ExamResource.objects.select_related(
            "exam",
            "subject",
            "year",
        ),
        id=resource_id,
    )

    ChoiceFormSet = get_exam_choice_formset(extra=4)

    if request.method == "POST":
        form = ExamQuestionForm(
            request.POST,
            request.FILES,
        )
    else:
        last_question_number = (
            resource.questions.order_by("-question_number")
            .values_list("question_number", flat=True)
            .first()
            or 0
        )

        form = ExamQuestionForm(
            initial={
                "resource": resource,
                "question_number": last_question_number + 1,
                "question_type": "mcq",
                "marks": 1,
                "published": True,
            }
        )

    configure_exam_question_form(form, resource)

    choice_formset = ChoiceFormSet(
        request.POST or None,
        request.FILES or None,
        instance=form.instance,
        prefix="choices",
    )

    if request.method == "POST":
        question_valid = form.is_valid()

        question_type = (
            form.cleaned_data.get("question_type")
            if question_valid
            else request.POST.get("question_type", "mcq")
        )

        choices_valid = True

        if question_type == "mcq":
            choices_valid = choice_formset.is_valid()

            if choices_valid:
                choices_valid = validate_exam_question_choices(
                    choice_formset,
                )

        if question_valid and choices_valid:
            try:
                with transaction.atomic():
                    question = form.save(commit=False)
                    question.resource = resource

                    question.full_clean()
                    question.save()

                    if question.question_type == "mcq":
                        choice_formset.instance = question
                        save_exam_question_choices(
                            question,
                            choice_formset,
                        )
                    else:
                        question.choices.all().delete()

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
                    f"Question {question.question_number} and its answer choices "
                    "were created successfully.",
                )

                return redirect(
                    "admin_dashboard:exam_question_detail",
                    question_id=question.id,
                )

    return render(
        request,
        "admin_dashboard/exam_question_form.html",
        {
            "form": form,
            "choice_formset": choice_formset,
            "resource": resource,
            "exam": resource.exam,
            "page_title": "Create Exam Question",
            "page_subtitle": (
                f"Add a question and its answer choices to {resource.title}."
            ),
            "form_action": "Create Question",
            "is_edit": False,
        },
    )


@admin_required
def exam_question_detail(request, question_id):
    question = get_object_or_404(
        ExamQuestion.objects.select_related(
            "resource",
            "resource__exam",
            "resource__subject",
            "resource__year",
            "source_question",
            "source_question__resource",
        ).prefetch_related("choices"),
        id=question_id,
    )

    return render(
        request,
        "admin_dashboard/exam_question_detail.html",
        {
            "question": question,
            "resource": question.resource,
            "exam": question.resource.exam,
            "choices": question.choices.all(),
        },
    )


@admin_required
def exam_question_edit(request, question_id):
    question = get_object_or_404(
        ExamQuestion.objects.select_related(
            "resource",
            "resource__exam",
            "resource__subject",
            "resource__year",
        ).prefetch_related("choices"),
        id=question_id,
    )

    resource = question.resource

    ChoiceFormSet = get_exam_choice_formset(extra=0)

    if request.method == "POST":
        form = ExamQuestionForm(
            request.POST,
            request.FILES,
            instance=question,
        )
    else:
        form = ExamQuestionForm(
            instance=question,
        )

    configure_exam_question_form(form, resource)

    choice_formset = ChoiceFormSet(
        request.POST or None,
        request.FILES or None,
        instance=question,
        prefix="choices",
    )

    if request.method == "POST":
        question_valid = form.is_valid()

        question_type = (
            form.cleaned_data.get("question_type")
            if question_valid
            else request.POST.get(
                "question_type",
                question.question_type,
            )
        )

        choices_valid = True

        if question_type == "mcq":
            choices_valid = choice_formset.is_valid()

            if choices_valid:
                choices_valid = validate_exam_question_choices(
                    choice_formset,
                )

        if question_valid and choices_valid:
            try:
                with transaction.atomic():
                    updated_question = form.save(commit=False)
                    updated_question.resource = resource

                    updated_question.full_clean()
                    updated_question.save()

                    if updated_question.question_type == "mcq":
                        choice_formset.instance = updated_question
                        save_exam_question_choices(
                            updated_question,
                            choice_formset,
                        )
                    else:
                        updated_question.choices.all().delete()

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
                    "Exam question and its answer choices were updated successfully.",
                )

                return redirect(
                    "admin_dashboard:exam_question_detail",
                    question_id=updated_question.id,
                )

    return render(
        request,
        "admin_dashboard/exam_question_form.html",
        {
            "form": form,
            "choice_formset": choice_formset,
            "question": question,
            "resource": resource,
            "exam": resource.exam,
            "page_title": "Edit Exam Question",
            "page_subtitle": (
                f"Update Question {question.question_number} "
                "and its answer choices."
            ),
            "form_action": "Save Changes",
            "is_edit": True,
        },
    )


@admin_required
def exam_question_delete(request, question_id):
    question = get_object_or_404(
        ExamQuestion.objects.select_related("resource"),
        id=question_id,
    )

    if request.method == "POST":
        resource_id = question.resource_id
        question_number = question.question_number

        question.delete()

        messages.success(
            request,
            f"Question {question_number} was deleted successfully.",
        )

        return redirect(
            "admin_dashboard:exam_questions",
            resource_id=resource_id,
        )

    return redirect(
        "admin_dashboard:exam_question_detail",
        question_id=question.id,
    )


@admin_required
def exam_question_bulk_create(request, resource_id):
    resource = get_object_or_404(
        ExamResource.objects.select_related(
            "exam",
            "subject",
            "year",
        ),
        id=resource_id,
    )

    # Bulk question entry is exclusively for Past Questions.
    if resource.resource_type != "past_questions":
        messages.error(
            request,
            "Bulk question entry is only available for Past Questions resources.",
        )
        return redirect(
            "admin_dashboard:exam_resource_detail",
            resource_id=resource.id,
        )

    last_question_number = (
        resource.questions.order_by("-question_number")
        .values_list("question_number", flat=True)
        .first()
        or 0
    )

    last_order = (
        resource.questions.order_by("-order")
        .values_list("order", flat=True)
        .first()
        or 0
    )

    initial_question = {
        "question_number": last_question_number + 1,
        "question_type": "mcq",
        "question_text": "",
        "explanation": "",
        "marks": 1,
        "order": last_order + 1,
        "choices": ["", "", "", ""],
        "correct_choice": "0",
        "published": True,
        "errors": [],
    }

    bulk_errors = []
    form_data = [initial_question]

    if request.method == "POST":
        try:
            question_count = int(
                request.POST.get("question_count", "0")
            )
        except (TypeError, ValueError):
            question_count = 0

        if question_count < 1:
            bulk_errors.append(
                "Add at least one question before submitting."
            )
            question_count = 1

        if question_count > 50:
            bulk_errors.append(
                "You can submit a maximum of 50 questions at a time."
            )
            question_count = 50

        form_data = []
        validated_questions = []
        used_question_numbers = set()

        for index in range(question_count):
            prefix = f"question_{index}_"

            data = {
                "question_number": request.POST.get(
                    prefix + "question_number", ""
                ).strip(),
                "question_type": request.POST.get(
                    prefix + "question_type", "mcq"
                ).strip(),
                "question_text": request.POST.get(
                    prefix + "question_text", ""
                ).strip(),
                "explanation": request.POST.get(
                    prefix + "explanation", ""
                ).strip(),
                "marks": request.POST.get(
                    prefix + "marks", "1"
                ).strip(),
                "order": request.POST.get(
                    prefix + "order",
                    str(last_order + index + 1),
                ).strip(),
                "choices": [
                    request.POST.get(
                        f"{prefix}choice_{choice_index}", ""
                    ).strip()
                    for choice_index in range(4)
                ],
                "correct_choice": request.POST.get(
                    prefix + "correct_choice", ""
                ).strip(),
                "published": (
                    prefix + "published" in request.POST
                ),
                "errors": [],
            }

            form_data.append(data)

            if data["question_type"] not in (
                "mcq",
                "theory",
                "practical",
            ):
                data["errors"].append(
                    "Select a valid question type."
                )
                continue

            if not data["question_text"]:
                data["errors"].append(
                    "Question text is required."
                )
                continue

            try:
                question_number = int(data["question_number"])
                marks = int(data["marks"])
                order = int(data["order"])
            except (TypeError, ValueError):
                data["errors"].append(
                    "Question number, marks and order must be valid numbers."
                )
                continue

            if question_number < 1:
                data["errors"].append(
                    "Question number must be greater than zero."
                )

            if marks < 1:
                data["errors"].append(
                    "Marks must be at least 1."
                )

            if order < 0:
                data["errors"].append(
                    "Order cannot be negative."
                )

            if question_number in used_question_numbers:
                data["errors"].append(
                    f"Question number {question_number} appears more than once in this batch."
                )
            else:
                used_question_numbers.add(question_number)

            # Prevent duplicate question numbers already in this resource.
            if resource.questions.filter(
                question_number=question_number,
            ).exists():
                data["errors"].append(
                    f"Question number {question_number} already exists in this resource."
                )

            correct_choice_index = None

            if data["question_type"] == "mcq":
                if any(not choice for choice in data["choices"]):
                    data["errors"].append(
                        "All four answer choices are required for an MCQ."
                    )

                if data["correct_choice"] not in (
                    "0",
                    "1",
                    "2",
                    "3",
                ):
                    data["errors"].append(
                        "Select exactly one correct answer."
                    )
                else:
                    correct_choice_index = int(
                        data["correct_choice"]
                    )

            if data["errors"]:
                continue

            image_file = request.FILES.get(
                prefix + "image"
            )

            question = ExamQuestion(
                resource=resource,
                question_number=question_number,
                question_type=data["question_type"],
                question_text=data["question_text"],
                explanation=data["explanation"],
                marks=marks,
                order=order,
                published=data["published"],
            )

            if image_file:
                question.image = image_file

            try:
                question.full_clean()
            except ValidationError as exc:
                if hasattr(exc, "message_dict"):
                    for field_errors in exc.message_dict.values():
                        data["errors"].extend(field_errors)
                else:
                    data["errors"].extend(exc.messages)

                continue

            validated_questions.append({
                "question": question,
                "choices": data["choices"],
                "correct_choice_index": correct_choice_index,
                "question_type": data["question_type"],
            })

        has_question_errors = any(
            data["errors"] for data in form_data
        )

        if not bulk_errors and not has_question_errors:
            try:
                with transaction.atomic():
                    for item in validated_questions:
                        question = item["question"]
                        question.save()

                        if item["question_type"] == "mcq":
                            for choice_index, choice_text in enumerate(
                                item["choices"]
                            ):
                                choice = ExamChoice(
                                    question=question,
                                    text=choice_text,
                                    is_correct=(
                                        choice_index
                                        == item["correct_choice_index"]
                                    ),
                                    order=choice_index + 1,
                                )

                                choice.full_clean()
                                choice.save()

            except ValidationError as exc:
                bulk_errors.extend(exc.messages)

            except IntegrityError:
                bulk_errors.append(
                    "The questions could not be saved because of a database conflict. "
                    "Check question numbers and try again."
                )

            else:
                messages.success(
                    request,
                    f"{len(validated_questions)} questions "
                    f"were added successfully to {resource.title}.",
                )

                return redirect(
                    "admin_dashboard:exam_questions",
                    resource_id=resource.id,
                )

    return render(
        request,
        "admin_dashboard/exam_question_bulk_form.html",
        {
            "resource": resource,
            "exam": resource.exam,
            "form_data": form_data,
            "bulk_errors": bulk_errors,
            "next_question_number": last_question_number + 1,
            "page_title": "Bulk Add Exam Questions",
            "page_subtitle": (
                f"Add multiple questions to {resource.title}."
            ),
        },
    )


@admin_required
def exam_choices(request, question_id):
    question = get_object_or_404(
        ExamQuestion.objects.select_related(
            "resource",
            "resource__exam",
        ).prefetch_related("choices"),
        id=question_id,
    )

    choices = question.choices.order_by("order", "id")

    context = {
        "question": question,
        "resource": question.resource,
        "exam": question.resource.exam,
        "choices": choices,
        "choice_count": choices.count(),
        "correct_choice_count": choices.filter(
            is_correct=True,
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/exam_choices.html",
        context,
    )


@admin_required
def exam_choice_create(request, question_id):
    question = get_object_or_404(
        ExamQuestion.objects.select_related(
            "resource",
            "resource__exam",
        ),
        id=question_id,
    )

    if question.question_type != "mcq":
        messages.error(
            request,
            "Answer choices can only be added to multiple-choice questions.",
        )
        return redirect(
            "admin_dashboard:exam_question_detail",
            question_id=question.id,
        )

    if request.method == "POST":
        form = ExamChoiceForm(request.POST)

        if form.is_valid():
            choice = form.save(commit=False)
            choice.question = question

            try:
                choice.full_clean()

                with transaction.atomic():
                    if choice.is_correct:
                        question.choices.update(is_correct=False)

                    choice.save()

            except ValidationError as exc:
                if hasattr(exc, "message_dict"):
                    for field, errors in exc.message_dict.items():
                        for error in errors:
                            form.add_error(field, error)
                else:
                    form.add_error(None, exc)

            else:
                messages.success(
                    request,
                    "Answer choice created successfully.",
                )

                return redirect(
                    "admin_dashboard:exam_choices",
                    question_id=question.id,
                )
    else:
        form = ExamChoiceForm(
            initial={
                "order": question.choices.count() + 1,
            }
        )

    return render(
        request,
        "admin_dashboard/exam_choice_form.html",
        {
            "form": form,
            "question": question,
            "resource": question.resource,
            "exam": question.resource.exam,
            "page_title": "Add Answer Choice",
            "page_subtitle": (
                f"Add an answer option to Question "
                f"{question.question_number}."
            ),
            "form_action": "Create Choice",
            "is_edit": False,
        },
    )


@admin_required
def exam_choice_edit(request, choice_id):
    choice = get_object_or_404(
        ExamChoice.objects.select_related(
            "question",
            "question__resource",
            "question__resource__exam",
        ),
        id=choice_id,
    )

    question = choice.question

    if request.method == "POST":
        form = ExamChoiceForm(
            request.POST,
            instance=choice,
        )

        if form.is_valid():
            updated_choice = form.save(commit=False)

            try:
                updated_choice.full_clean()

                with transaction.atomic():
                    if updated_choice.is_correct:
                        question.choices.exclude(
                            id=updated_choice.id,
                        ).update(is_correct=False)

                    updated_choice.save()

            except ValidationError as exc:
                if hasattr(exc, "message_dict"):
                    for field, errors in exc.message_dict.items():
                        for error in errors:
                            form.add_error(field, error)
                else:
                    form.add_error(None, exc)

            else:
                messages.success(
                    request,
                    "Answer choice updated successfully.",
                )

                return redirect(
                    "admin_dashboard:exam_choices",
                    question_id=question.id,
                )
    else:
        form = ExamChoiceForm(instance=choice)

    return render(
        request,
        "admin_dashboard/exam_choice_form.html",
        {
            "form": form,
            "choice": choice,
            "question": question,
            "resource": question.resource,
            "exam": question.resource.exam,
            "page_title": "Edit Answer Choice",
            "page_subtitle": (
                f"Update an option for Question "
                f"{question.question_number}."
            ),
            "form_action": "Save Changes",
            "is_edit": True,
        },
    )


@admin_required
def exam_choice_delete(request, choice_id):
    choice = get_object_or_404(
        ExamChoice.objects.select_related("question"),
        id=choice_id,
    )

    question_id = choice.question_id

    if request.method == "POST":
        choice.delete()

        messages.success(
            request,
            "Answer choice deleted successfully.",
        )

    return redirect(
        "admin_dashboard:exam_choices",
        question_id=question_id,
    )

