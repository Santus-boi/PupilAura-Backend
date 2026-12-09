
@admin_required
def resource_generator(request):
    import csv
    import io
    from decimal import Decimal, InvalidOperation

    from django.contrib import messages
    from django.core.exceptions import ValidationError
    from django.db import transaction
    from django.shortcuts import get_object_or_404, render

    from exam_prep.models import (
        Exam,
        ExamSubject,
        ExamYear,
        ExamResource,
        ExamQuestion,
        ExamChoice,
    )

    exams = Exam.objects.prefetch_related(
        "subjects",
        "years",
    ).order_by("name")

    existing_resources = ExamResource.objects.select_related(
        "exam",
        "subject",
        "year",
    ).order_by("-id")

    context = {
        "exams": exams,
        "existing_resources": existing_resources,
    }

    if request.method == "POST":
        mode = request.POST.get("mode", "new")
        csv_file = request.FILES.get("csv_file")

        try:
            if mode not in {"new", "existing"}:
                raise ValidationError("Invalid import mode.")

            if not csv_file:
                raise ValidationError("Please select a CSV file.")

            if not csv_file.name.lower().endswith(".csv"):
                raise ValidationError("Only CSV files are supported.")

            try:
                decoded_file = csv_file.read().decode("utf-8-sig")
            except UnicodeDecodeError:
                raise ValidationError(
                    "The CSV file must use UTF-8 encoding."
                )

            reader = csv.DictReader(io.StringIO(decoded_file))

            if not reader.fieldnames:
                raise ValidationError("The CSV file is empty.")

            normalized_headers = {
                header.strip().lower()
                for header in reader.fieldnames
                if header
            }

            required_columns = {
                "option_a",
                "option_b",
                "option_c",
                "option_d",
            }

            if not (
                {"question_text", "question"} & normalized_headers
            ):
                raise ValidationError(
                    "CSV must contain a question_text or question column."
                )

            if not (
                {"correct", "answer"} & normalized_headers
            ):
                raise ValidationError(
                    "CSV must contain a correct or answer column."
                )

            missing_columns = required_columns - normalized_headers

            if missing_columns:
                raise ValidationError(
                    "Missing CSV columns: "
                    + ", ".join(sorted(missing_columns))
                )

            if mode == "new":
                exam = get_object_or_404(
                    Exam,
                    pk=request.POST.get("exam"),
                )

                subject = get_object_or_404(
                    ExamSubject,
                    pk=request.POST.get("new_subject"),
                    exam=exam,
                )

                resource_type = request.POST.get(
                    "new_resource_type"
                )

                valid_types = dict(ExamResource.RESOURCE_TYPES)

                if resource_type not in valid_types:
                    raise ValidationError(
                        "Select a valid resource type."
                    )

                title = request.POST.get(
                    "new_title", ""
                ).strip()

                if not title:
                    raise ValidationError(
                        "Resource title is required."
                    )

                year_id = request.POST.get("new_year")
                year = None

                if resource_type == "past_questions" and not year_id:
                    raise ValidationError(
                        "An examination year is required for Past Questions."
                    )

                if year_id:
                    year = get_object_or_404(
                        ExamYear,
                        pk=year_id,
                        exam=exam,
                    )

                price_value = request.POST.get(
                    "new_price", ""
                ).strip()

                price = None

                if price_value:
                    try:
                        price = Decimal(price_value)
                    except InvalidOperation:
                        raise ValidationError(
                            "Enter a valid resource price."
                        )

                    if price < 0:
                        raise ValidationError(
                            "Resource price cannot be negative."
                        )

                resource = ExamResource(
                    exam=exam,
                    subject=subject,
                    year=year,
                    resource_type=resource_type,
                    title=title,
                    price=price,
                    published=(
                        request.POST.get("new_published") == "on"
                    ),
                )

                resource.full_clean()

            else:
                resource = get_object_or_404(
                    ExamResource.objects.select_related(
                        "exam",
                        "subject",
                        "year",
                    ),
                    pk=request.POST.get("resource"),
                )

                if not resource.pk:
                    raise ValidationError(
                        "Select an existing resource."
                    )

            imported_count = 0

            with transaction.atomic():
                if mode == "new":
                    resource.save()

                existing_numbers = set(
                    resource.questions.values_list(
                        "question_number",
                        flat=True,
                    )
                )

                next_number = (
                    max(existing_numbers, default=0) + 1
                )

                for row_number, row in enumerate(reader, start=2):
                    data = {
                        str(key).strip().lower(): (
                            value.strip()
                            if isinstance(value, str)
                            else ""
                        )
                        for key, value in row.items()
                        if key
                    }

                    question_text = (
                        data.get("question_text")
                        or data.get("question")
                        or ""
                    ).strip()

                    if not question_text:
                        continue

                    answer = (
                        data.get("correct")
                        or data.get("answer")
                        or ""
                    ).strip().upper()

                    if answer not in {"A", "B", "C", "D"}:
                        raise ValidationError(
                            f"Invalid correct answer at CSV row "
                            f"{row_number}. Use A, B, C or D."
                        )

                    options = {
                        "A": data.get("option_a", ""),
                        "B": data.get("option_b", ""),
                        "C": data.get("option_c", ""),
                        "D": data.get("option_d", ""),
                    }

                    if any(not value for value in options.values()):
                        raise ValidationError(
                            f"An option is missing at CSV row "
                            f"{row_number}."
                        )

                    number_value = data.get("question_number", "")

                    if number_value:
                        try:
                            question_number = int(number_value)
                        except ValueError:
                            raise ValidationError(
                                f"Invalid question number at CSV row "
                                f"{row_number}."
                            )
                    else:
                        question_number = next_number

                    if question_number < 1:
                        raise ValidationError(
                            f"Question number must be positive at "
                            f"CSV row {row_number}."
                        )

                    if question_number in existing_numbers:
                        raise ValidationError(
                            f"Question number {question_number} already "
                            f"exists in this resource."
                        )

                    marks_value = data.get("marks", "1") or "1"

                    try:
                        marks = int(marks_value)
                    except ValueError:
                        raise ValidationError(
                            f"Invalid marks value at CSV row "
                            f"{row_number}."
                        )

                    if marks < 0:
                        raise ValidationError(
                            f"Marks cannot be negative at CSV row "
                            f"{row_number}."
                        )

                    question = ExamQuestion(
                        resource=resource,
                        question_number=question_number,
                        question_text=question_text,
                        correct_answer=answer,
                        explanation=data.get("explanation", ""),
                        marks=marks,
                        order=next_number,
                    )

                    question.full_clean()
                    question.save()

                    for index, (label, option_text) in enumerate(
                        options.items(),
                        start=1,
                    ):
                        ExamChoice.objects.create(
                            question=question,
                            text=option_text,
                            is_correct=(label == answer),
                            order=index,
                        )

                    existing_numbers.add(question_number)
                    next_number = max(
                        next_number + 1,
                        question_number + 1,
                    )
                    imported_count += 1

                if imported_count == 0:
                    raise ValidationError(
                        "No valid questions were found in the CSV file."
                    )

            messages.success(
                request,
                f"Successfully imported {imported_count} questions "
                f"into {resource.title}.",
            )

            context["import_result"] = {
                "questions": imported_count,
                "choices": imported_count * 4,
                "resource_title": resource.title,
                "exam_name": resource.exam.name,
                "subject_name": resource.subject.name,
                "year": (
                    resource.year.year
                    if resource.year_id
                    else "Not specified"
                ),
                "resource_id": resource.pk,
            }

        except (ValidationError, ValueError, InvalidOperation) as exc:
            if hasattr(exc, "messages"):
                for error in exc.messages:
                    messages.error(request, error)
            else:
                messages.error(request, str(exc))

        except Exception as exc:
            messages.error(
                request,
                f"Import failed: {str(exc)}",
            )

        context["mode"] = mode

    return render(
        request,
        "admin_dashboard/resource_generator.html",
        context,
    )
