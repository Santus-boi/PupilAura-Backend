from django import forms
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from learning.models import Course, SchoolClass, Subject
from exam_prep.models import Exam, ExamSubject, ExamResource
from tech.models import TechCourse, TechModule, TechLesson, TechLessonResource

from .admin_access import admin_required


class PriceUpdateForm(forms.Form):
    price = forms.DecimalField(
        label="Price (₦)",
        required=False,
        min_value=0,
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter price, or leave blank for free",
                "min": "0",
                "step": "0.01",
            }
        ),
    )

@admin_required
def pricing_overview(request):
    """Review prices and edit individual prices from the admin dashboard."""

    # Only these approved model types can be edited through this view.
    price_models = {
        "school_class": SchoolClass,
        "subject": Subject,
        "course": Course,
        "exam": Exam,
        "exam_subject": ExamSubject,
        "exam_resource": ExamResource,
        "tech_course": TechCourse,
        "tech_module": TechModule,
        "tech_lesson": TechLesson,
        "tech_lesson_resource": TechLessonResource,
    }

    edit_type = request.GET.get("edit_type", "")
    edit_id = request.GET.get("edit_id", "")
    edit_item = None
    price_form = None

    # Handle an edit request only when its model type is permitted.
    if edit_type and edit_type not in price_models:
        messages.error(request, "Invalid pricing item.")
        return redirect("admin_dashboard:pricing_overview")

    if edit_type:
        model = price_models[edit_type]
        edit_item = get_object_or_404(model, pk=edit_id)

        if request.method == "POST":
            price_form = PriceUpdateForm(request.POST)

            if price_form.is_valid():
                new_price = price_form.cleaned_data["price"]
                price_field = model._meta.get_field("price")

                # School classes, subjects, and courses use zero for free.
                # Exam and Tech models allow a blank/None price.
                if new_price is None and not price_field.null:
                    new_price = 0

                edit_item.price = new_price
                edit_item.save(update_fields=["price"])

                messages.success(
                    request,
                    f"Price for '{edit_item}' updated successfully.",
                )

                return redirect("admin_dashboard:pricing_overview")
        else:
            price_form = PriceUpdateForm(
                initial={"price": edit_item.price}
            )

    pricing_sections = [
        {
            "title": "School Classes",
            "description": "Packages for complete school classes.",
            "items": list(SchoolClass.objects.all()),
            "name_field": "name",
            "model_key": "school_class",
        },
        {
            "title": "School Subjects",
            "description": "Individual school subjects.",
            "items": list(Subject.objects.all()),
            "name_field": "name",
            "model_key": "subject",
        },
        {
            "title": "Independent Courses",
            "description": "Courses outside the school-class structure.",
            "items": list(Course.objects.all()),
            "name_field": "title",
            "model_key": "course",
        },
        {
            "title": "Exam Packages",
            "description": "Complete examination packages.",
            "items": list(Exam.objects.all()),
            "name_field": "name",
            "model_key": "exam",
        },
        {
            "title": "Exam Subjects",
            "description": "Individual subjects within an examination.",
            "items": list(
                ExamSubject.objects.select_related("exam").all()
            ),
            "name_field": "name",
            "model_key": "exam_subject",
        },
        {
            "title": "Exam Resources",
            "description": "Past questions, solutions, and other resources.",
            "items": list(
                ExamResource.objects.select_related(
                    "exam", "subject", "year"
                ).all()
            ),
            "name_field": "title",
            "model_key": "exam_resource",
        },
        {
            "title": "Tech Courses",
            "description": "Complete digital-skills courses.",
            "items": list(
                TechCourse.objects.select_related("category").all()
            ),
            "name_field": "title",
            "model_key": "tech_course",
        },
        {
            "title": "Tech Modules",
            "description": "Individual modules within Tech courses.",
            "items": list(
                TechModule.objects.select_related("course").all()
            ),
            "name_field": "title",
            "model_key": "tech_module",
        },
        {
            "title": "Tech Lessons",
            "description": "Individual lessons within Tech modules.",
            "items": list(
                TechLesson.objects.select_related(
                    "module", "module__course"
                ).all()
            ),
            "name_field": "title",
            "model_key": "tech_lesson",
        },
        {
            "title": "Tech Lesson Resources",
            "description": "Downloadable resources for Tech lessons.",
            "items": list(
                TechLessonResource.objects.select_related("lesson").all()
            ),
            "name_field": "title",
            "model_key": "tech_lesson_resource",
        },
    ]

    total_items = 0
    paid_items = 0
    free_items = 0
    paid_value = 0

    for section in pricing_sections:
        section_paid = 0
        section_free = 0

        for item in section["items"]:
            price = item.price
            item.display_price = price
            item.display_price_formatted = (
                f"{price:,.2f}" if price is not None else "0.00"
            )
            item.is_paid = price is not None and price > 0
            item.is_free = not item.is_paid

            if item.is_paid:
                section_paid += 1
                paid_value += price
            else:
                section_free += 1

        section["total_count"] = len(section["items"])
        section["paid_count"] = section_paid
        section["free_count"] = section_free

        total_items += section["total_count"]
        paid_items += section_paid
        free_items += section_free

    context = {
        "pricing_sections": pricing_sections,
        "total_items": total_items,
        "paid_items": paid_items,
        "free_items": free_items,
        "paid_value": paid_value,
        "paid_value_formatted": f"{paid_value:,.2f}",
        "edit_item": edit_item,
        "edit_type": edit_type,
        "price_form": price_form,
    }

    return render(
        request,
        "admin_dashboard/pricing_overview.html",
        context,
    )

