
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

from .admin_access import admin_required


@admin_required
def resource_generator(request):
    # ---------- helpers ----------

    def _parse_int(value, default=1):
        try:
            return int(str(value).strip() or default)
        except (TypeError, ValueError):
            return default

    def _clean(value):
        return str(value or "").strip()

    # ---------- available exams ----------

    exams = Exam.objects.all().order_by("order", "name")

    existing_resources = (
        ExamResource.objects
        .select_related("exam", "subject", "year")
        .order_by("-id", "title")
    )

    # ---------- handle upload ----------

    if request.method == "POST":

        import_result = None
        import_errors = []

        mode = request.POST.get("mode", "new")

        selected_exam_id = request.POST.get("exam") or None
        selected_resource_id = request.POST.get("resource") or None

        # NEW-mode extras
        new_title = _clean(request.POST.get("new_title"))
        new_subject_id = request.POST.get("new_subject") or None
        new_year_id = request.POST.get("new_year") or None

        new_resource_type = (
            request.POST.get("new_resource_type") or "past_questions"
        )

        new_price_raw = _clean(request.POST.get("new_price"))
        new_published = request.POST.get("new_published") == "on"

        uploaded = request.FILES.get("csv_file")

        # ---------- validation ----------

        if not uploaded:
            import_errors.append(
                "Please select a CSV file to upload."
            )

        elif not uploaded.name.lower().endswith(".csv"):
            import_errors.append(
                "File must have a .csv extension."
            )

        if mode == "new":
            if not selected_exam_id:
                import_errors.append(
                    "Please choose an examination."
                )

            if not new_title:
                import_errors.append(
                    "Please provide a resource title."
                )

            if not new_subject_id:
                import_errors.append(
                    "Please choose a subject."
                )

            if not new_year_id:
                import_errors.append(
                    "Please choose a year."
                )

        elif mode == "existing":
            if not selected_resource_id:
                import_errors.append(
                    "Please choose an existing resource."
                )

        else:
            import_errors.append(
                "Invalid import mode."
            )

        # ---------- parse and import ----------

        if not import_errors:

            try:
                # Decode CSV file.
                raw = uploaded.read()

                try:
                    text = raw.decode("utf-8-sig")
                except UnicodeDecodeError:
                    text = raw.decode("latin-1")

                reader = csv.DictReader(
                    io.StringIO(text)
                )

                required_columns = {
                    "question_number",
                    "question_text",
                    "option_a",
                    "option_b",
                    "option_c",
                    "option_d",
                    "correct",
                }

                missing = (
                    required_columns
                    - set(reader.fieldnames or [])
                )

                if missing:
                    raise ValueError(
                        "CSV is missing required column(s): "
                        + ", ".join(sorted(missing))
                    )

                rows = list(reader)

                if not rows:
                    raise ValueError(
                        "CSV file is empty."
                    )

                # ---------- atomic database operation ----------
                # Resource creation and question import must succeed
                # together. Any failure rolls back everything.

                with transaction.atomic():

                    # Resolve existing resource or create a new one.
                    if mode == "existing":

                        resource = get_object_or_404(
                            ExamResource,
                            id=selected_resource_id,
                        )

                    else:

                        exam = get_object_or_404(
                            Exam,
                            id=selected_exam_id,
                        )

                        subject = get_object_or_404(
                            ExamSubject,
                            id=new_subject_id,
                            exam=exam,
                        )

                        year = get_object_or_404(
                            ExamYear,
                            id=new_year_id,
                            exam=exam,
                        )

                        price = None

                        if new_price_raw:
                            try:
                                price = Decimal(new_price_raw)
                            except InvalidOperation:
                                raise ValueError(
                                    "Please enter a valid resource price."
                                )

                        resource = ExamResource(
                            exam=exam,
                            subject=subject,
                            year=year,
                            resource_type=new_resource_type,
                            title=new_title,
                            price=price,
                            published=new_published,
                        )

                        resource.full_clean()
                        resource.save()

                    # ---------- questions and choices ----------

                    imported_questions = 0
                    imported_choices = 0

                    start_order = resource.questions.count()

                    option_fields = [
                        ("A", "option_a"),
                        ("B", "option_b"),
                        ("C", "option_c"),
                        ("D", "option_d"),
                    ]

                    for index, row in enumerate(rows, start=1):

                        qn_raw = _clean(
                            row.get("question_number")
                        )

                        qn = _parse_int(
                            qn_raw,
                            default=index,
                        )

                        qtext = _clean(
                            row.get("question_text")
                        )

                        if not qtext:
                            raise ValueError(
                                f"Row {index}: question_text is empty."
                            )

                        correct = _clean(
                            row.get("correct")
                        ).upper()

                        if correct not in ("A", "B", "C", "D"):
                            raise ValueError(
                                f"Row {index}: 'correct' must be "
                                f"A, B, C or D "
                                f"(got '{correct}')."
                            )

                        marks = _parse_int(
                            row.get("marks"),
                            default=1,
                        )

                        if marks < 1:
                            raise ValueError(
                                f"Row {index}: marks must be at least 1."
                            )

                        explanation = _clean(
                            row.get("explanation")
                        )

                        question = ExamQuestion.objects.create(
                            resource=resource,
                            question_number=qn,
                            question_type="mcq",
                            question_text=qtext,
                            explanation=explanation,
                            marks=marks,
                            published=True,
                            order=start_order + index,
                        )

                        imported_questions += 1

                        for letter, field in option_fields:

                            choice_text = _clean(
                                row.get(field)
                            )

                            if not choice_text:
                                raise ValueError(
                                    f"Row {index}: {field} is empty."
                                )

                            ExamChoice.objects.create(
                                question=question,
                                text=choice_text,
                                is_correct=(letter == correct),
                                order="ABCD".index(letter) + 1,
                            )

                            imported_choices += 1

                # ---------- successful import result ----------
                # This runs only after the transaction commits.

                import_result = {
                    "resource_id": resource.id,
                    "resource_title": resource.title,
                    "exam_name": resource.exam.name,
                    "subject_name": resource.subject.name,
                    "year": resource.year.year,
                    "questions": imported_questions,
                    "choices": imported_choices,
                    "mode": mode,
                }

            except (ValueError, ValidationError) as exc:
                import_errors.append(str(exc))

            except Exception as exc:
                import_errors.append(
                    f"Import failed: {exc}"
                )

        # ---------- render result ----------

        if import_result:
            messages.success(
                request,
                (
                    f"Imported {import_result['questions']} "
                    f"question(s) and "
                    f"{import_result['choices']} choice(s) "
                    f"into '{import_result['resource_title']}'."
                ),
            )

        return render(
            request,
            "admin_dashboard/resource_generator.html",
            {
                "exams": exams,
                "existing_resources": existing_resources,
                "import_result": import_result,
                "import_errors": import_errors,
                "mode": mode,
            },
        )

    # ---------- GET: render empty form ----------

    return render(
        request,
        "admin_dashboard/resource_generator.html",
        {
            "exams": exams,
            "existing_resources": existing_resources,
            "import_result": None,
            "import_errors": [],
            "mode": "new",
        },
    )
