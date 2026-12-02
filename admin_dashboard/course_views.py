
from django.contrib import messages
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from learning.models import Course

from .admin_access import admin_required
from .forms import CourseForm


# ============================================================
# INDEPENDENT COURSES
# ============================================================

@admin_required
def courses(request):
    course_list = (
        Course.objects
        .select_related(
            "category",
            "education_level",
            "subject",
        )
        .order_by(
            "-created_at",
            "title",
        )
    )

    return render(
        request,
        "admin_dashboard/curriculum.html",
        {
            "courses": course_list,
            "course_count": course_list.count(),
            "courses_mode": True,
        },
    )


@admin_required
def course_create(request):
    if request.method == "POST":
        form = CourseForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            course = form.save()

            messages.success(
                request,
                "Course created successfully.",
            )

            return redirect(
                "admin_dashboard:curriculum"
            )
    else:
        form = CourseForm()

    return render(
        request,
        "admin_dashboard/course_form.html",
        {
            "form": form,
            "course_create_mode": True,
        },
    )


@admin_required
def course_detail(request, course_id):
    course = get_object_or_404(
        Course.objects.select_related(
            "category",
            "education_level",
            "subject",
        ),
        id=course_id,
    )

    return render(
        request,
        "admin_dashboard/curriculum.html",
        {
            "course": course,
            "course_detail_mode": True,
        },
    )


@admin_required
def course_edit(request, course_id):
    course = get_object_or_404(
        Course,
        id=course_id,
    )

    if request.method == "POST":
        form = CourseForm(
            request.POST,
            request.FILES,
            instance=course,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Course updated successfully.",
            )

            return redirect(
                "admin_dashboard:curriculum"
            )
    else:
        form = CourseForm(
            instance=course
        )

    return render(
        request,
        "admin_dashboard/course_form.html",
        {
            "form": form,
            "course": course,
            "course_edit_mode": True,
        },
    )


@admin_required
def course_delete(request, course_id):
    course = get_object_or_404(
        Course,
        id=course_id,
    )

    if request.method == "POST":
        try:
            course.delete()

            messages.success(
                request,
                "Course deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This course cannot be deleted because it is still in use.",
            )

    return redirect(
        "admin_dashboard:curriculum"
    )
