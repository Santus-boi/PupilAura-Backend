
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

    exams = Exam.objects.all().order_by("name")
    subjects = ExamSubject.objects.all().order_by("name")
    years = ExamYear.objects.all().order_by("-year")

    if request.method == "POST":
        exam_id = request.POST.get("exam")
        subject_id = request.POST.get("subject")
        new_resource_type = request.POST.get("resource_type")
        new_year_id = request.POST.get("year")
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        csv_file = request.FILES.get("csv_file")

        try:
            exam = get_object_or_404(Exam, pk=exam_id)
            subject = get_object_or_404(
                ExamSubject,
                pk=subject_id,
                exam=exam,
            )

            valid_resource_types = dict(
                ExamResource.RESOURCE_TYPES
            )

            if new_resource_type not in valid_resource_types:
                raise ValidationError("Select a valid resource type.")

            if not title:
                raise ValidationError("Resource title is required.")

            year = None

            if new_resource_type == "past_questions":
                if not new_year_id:
                    raise ValidationError(
                        "Select an examination year for past questions."
                    )

            if new_year_id:
                year = get_object_or_404(
                    ExamYear,
                    pk=new_year_id,
                    exam=exam,
                )

            if not csv_file:
                raise ValidationError("Upload a CSV file.")

            if not csv_file.name.lower().endswith(".csv"):
                raise ValidationError("Only CSV files are supported.")

            decoded_file = csv_file.read().decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(decoded_file))

            required_columns = {
                "question",
                "option_a",
                "option_b",
                "option_c",
                "option_d",
                "answer",
            }

            if not reader.fieldnames:
                raise ValidationError("The CSV file is empty.")

            available_columns = {
                column.strip().lower()
                for column in reader.fieldnames
            }

            missing_columns = required_columns - available_columns

            if missing_columns:
                raise ValidationError(
                    "Missing CSV columns: "
                    + ", ".join(sorted(missing_columns))
                )

            resource = None
            imported_count = 0

            with transaction.atomic():
                resource = ExamResource.objects.create(
                    exam=exam,
                    subject=subject,
                    year=year,
                    resource_type=new_resource_type,
                    title=title,
                    description=description,
                    published=False,
                )

                for row_number, row in enumerate(reader, start=2):
                    normalized_row = {
                        key.strip().lower(): (
                            value.strip() if value else ""
                        )
                        for key, value in row.items()
                        if key
                    }

                    question_text = normalized_row.get("question", "")

                    if not question_text:
                        continue

                    answer = normalized_row.get(
                        "answer", ""
                    ).strip().upper()

                    if answer not in {"A", "B", "C", "D"}:
                        raise ValidationError(
                            f"Invalid answer at CSV row {row_number}. "
                            "Use A, B, C or D."
                        )

                    options = {
                        "A": normalized_row.get("option_a", ""),
                        "B": normalized_row.get("option_b", ""),
                        "C": normalized_row.get("option_c", ""),
                        "D": normalized_row.get("option_d", ""),
                    }

                    if any(not value for value in options.values()):
                        raise ValidationError(
                            f"One or more options are empty "
                            f"at CSV row {row_number}."
                        )

                    explanation = normalized_row.get(
                        "explanation", ""
                    )

                    question = ExamQuestion.objects.create(
                        resource=resource,
                        question_text=question_text,
                        explanation=explanation,
                        correct_answer=answer,
                        order=imported_count + 1,
                    )

                    for option_key, option_text in options.items():
                        ExamChoice.objects.create(
                            question=question,
                            choice_label=option_key,
                            choice_text=option_text,
                            is_correct=(option_key == answer),
                        )

                    imported_count += 1

                if imported_count == 0:
                    raise ValidationError(
                        "No valid questions were found in the CSV file."
                    )

                resource.full_clean()
                resource.save()

            messages.success(
                request,
                f"Successfully imported {imported_count} questions "
                f"into {resource.title}.",
            )

            context = {
                "exams": exams,
                "subjects": subjects,
                "years": years,
                "import_result": {
                    "resource": resource,
                    "count": imported_count,
                    "year": (
                        resource.year.year
                        if resource.year_id
                        else "Not specified"
                    ),
                },
            }

            return render(
                request,
                "admin_dashboard/resource_generator.html",
                context,
            )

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

    context = {
        "exams": exams,
        "subjects": subjects,
        "years": years,
    }

    return render(
        request,
        "admin_dashboard/resource_generator.html",
        context,
    )
