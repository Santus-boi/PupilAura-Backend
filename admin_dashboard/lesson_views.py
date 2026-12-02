
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from assessments.models import Quiz
from learning.models import (
    Lesson,
    LessonImage,
    LessonResource,
    LessonVideo,
    Week,
)

from .admin_access import admin_required
from .forms import (
    LessonForm,
    LessonImageForm,
    LessonResourceForm,
    LessonVideoForm,
)


# ============================================================
# LESSONS
# ============================================================

@admin_required
def lessons(request):
    lesson_list = (
        Lesson.objects
        .select_related(
            "week",
            "week__term",
            "week__term__subject",
            "week__term__subject__school_class",
            "week__term__subject__school_class__education_level",
        )
        .order_by(
            "week__term__subject__school_class__education_level__order",
            "week__term__subject__school_class__order",
            "week__term__subject__name",
            "week__term__order",
            "week__number",
            "order",
        )
    )

    context = {
        "lessons": lesson_list,
        "lesson_count": lesson_list.count(),
        "total_lessons": Lesson.objects.count(),
        "total_weeks": Week.objects.count(),
        "lessons_mode": True,
    }

    return render(
        request,
        "admin_dashboard/lessons.html",
        context,
    )


@admin_required
def lesson_create(request):
    week_id = request.GET.get("week") or request.POST.get("week")

    if request.method == "POST":
        form = LessonForm(request.POST)

        if form.is_valid():
            lesson = form.save()

            messages.success(
                request,
                "Lesson created successfully.",
            )

            return redirect(
                "admin_dashboard:lesson_detail",
                lesson_id=lesson.id,
            )

    else:
        form = LessonForm(
            initial={
                "week": week_id,
            }
        )

    return render(
        request,
        "admin_dashboard/lesson_form.html",
        {
            "form": form,
            "week_id": week_id,
        },
    )


@admin_required
def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(
        Lesson.objects.select_related(
            "week",
            "week__term",
            "week__term__subject",
            "week__term__subject__school_class",
            "week__term__subject__school_class__education_level",
        ),
        id=lesson_id,
    )

    videos = (
        LessonVideo.objects
        .filter(lesson=lesson)
        .order_by("order", "id")
    )

    images = (
        LessonImage.objects
        .filter(lesson=lesson)
        .order_by("order", "id")
    )

    resources = (
        LessonResource.objects
        .filter(lesson=lesson)
        .order_by("order", "id")
    )

    quizzes = (
        Quiz.objects
        .filter(lesson=lesson)
        .order_by("id")
    )

    return render(
        request,
        "admin_dashboard/lesson_detail.html",
        {
            "lesson": lesson,
            "videos": videos,
            "images": images,
            "resources": resources,
            "quizzes": quizzes,
            "total_videos": videos.count(),
            "total_images": images.count(),
            "total_resources": resources.count(),
            "total_quizzes": quizzes.count(),
        },
    )


@admin_required
def lesson_edit(request, lesson_id):
    lesson = get_object_or_404(
        Lesson.objects.select_related("week"),
        id=lesson_id,
    )

    if request.method == "POST":
        form = LessonForm(
            request.POST,
            instance=lesson,
        )

        if form.is_valid():
            try:
                form.save()

                messages.success(
                    request,
                    "Lesson updated successfully.",
                )

                return redirect(
                    "admin_dashboard:lesson_detail",
                    lesson_id=lesson.id,
                )

            except ValidationError as exc:
                form.add_error(
                    None,
                    exc,
                )

            except IntegrityError:
                form.add_error(
                    None,
                    "A lesson with these details already exists.",
                )

    else:
        form = LessonForm(
            instance=lesson,
        )

    return render(
        request,
        "admin_dashboard/lesson_form.html",
        {
            "form": form,
            "lesson": lesson,
            "week": lesson.week,
            "edit_mode": True,
        },
    )


@admin_required
def lesson_delete(request, lesson_id):
    lesson = get_object_or_404(
        Lesson.objects.select_related("week"),
        id=lesson_id,
    )

    if request.method == "POST":
        video_count = LessonVideo.objects.filter(
            lesson=lesson
        ).count()

        image_count = LessonImage.objects.filter(
            lesson=lesson
        ).count()

        resource_count = LessonResource.objects.filter(
            lesson=lesson
        ).count()

        quiz_count = Quiz.objects.filter(
            lesson=lesson
        ).count()

        if any(
            [
                video_count,
                image_count,
                resource_count,
                quiz_count,
            ]
        ):
            messages.error(
                request,
                (
                    "This lesson cannot be deleted because it still "
                    "contains videos, images, resources, or quizzes. "
                    "Remove its associated content first."
                ),
            )

            return redirect(
                "admin_dashboard:lesson_detail",
                lesson_id=lesson.id,
            )

        week_id = lesson.week_id

        try:
            lesson.delete()

            messages.success(
                request,
                "Lesson deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This lesson cannot be deleted because it is still in use.",
            )

        return redirect(
            "admin_dashboard:week_detail",
            week_id=week_id,
        )

    return redirect(
        "admin_dashboard:lesson_detail",
        lesson_id=lesson.id,
    )


# ============================================================
# LESSON CONTENT
# ============================================================

@admin_required
def lesson_content(request, lesson_id):
    lesson = get_object_or_404(
        Lesson.objects.select_related(
            "week",
            "week__term",
            "week__term__subject",
            "week__term__subject__school_class",
            "week__term__subject__school_class__education_level",
        ),
        id=lesson_id,
    )

    videos = (
        lesson.videos
        .all()
        .order_by("order", "id")
    )

    images = (
        lesson.images
        .all()
        .order_by("order", "id")
    )

    resources = (
        lesson.resources
        .all()
        .order_by("order", "id")
    )

    quizzes = (
        Quiz.objects
        .filter(lesson=lesson)
        .prefetch_related("questions")
        .order_by(
            "-created_at",
            "title",
        )
    )

    return render(
        request,
        "admin_dashboard/lesson_content.html",
        {
            "lesson": lesson,
            "videos": videos,
            "images": images,
            "resources": resources,
            "quizzes": quizzes,
            "lesson_content_mode": True,
        },
    )


# ============================================================
# LESSON VIDEOS
# ============================================================

@admin_required
def lesson_video_add(request, lesson_id):
    lesson = get_object_or_404(
        Lesson,
        id=lesson_id,
    )

    if request.method == "POST":
        form = LessonVideoForm(request.POST)

        if form.is_valid():
            video = form.save(commit=False)
            video.lesson = lesson
            video.save()

            messages.success(
                request,
                "Lesson video added successfully.",
            )

            return redirect(
                "admin_dashboard:lesson_detail",
                lesson_id=lesson.id,
            )

    else:
        form = LessonVideoForm()

    return render(
        request,
        "admin_dashboard/lesson_video_form.html",
        {
            "form": form,
            "lesson": lesson,
            "lesson_video_form_mode": True,
        },
    )


@admin_required
def lesson_video_edit(request, video_id):
    video = get_object_or_404(
        LessonVideo.objects.select_related("lesson"),
        id=video_id,
    )

    if request.method == "POST":
        form = LessonVideoForm(
            request.POST,
            instance=video,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Lesson video updated successfully.",
            )

            return redirect(
                "admin_dashboard:lesson_detail",
                lesson_id=video.lesson_id,
            )

    else:
        form = LessonVideoForm(
            instance=video,
        )

    return render(
        request,
        "admin_dashboard/lesson_video_form.html",
        {
            "form": form,
            "lesson": video.lesson,
            "video": video,
            "lesson_video_form_mode": True,
            "edit_mode": True,
        },
    )


@admin_required
def lesson_video_delete(request, video_id):
    video = get_object_or_404(
        LessonVideo.objects.select_related("lesson"),
        id=video_id,
    )

    lesson_id = video.lesson_id

    if request.method == "POST":
        video.delete()

        messages.success(
            request,
            "Lesson video deleted successfully.",
        )

    return redirect(
        "admin_dashboard:lesson_detail",
        lesson_id=lesson_id,
    )


# ============================================================
# LESSON IMAGES
# ============================================================

@admin_required
def lesson_image_add(request, lesson_id):
    lesson = get_object_or_404(
        Lesson,
        id=lesson_id,
    )

    if request.method == "POST":
        form = LessonImageForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            image = form.save(commit=False)
            image.lesson = lesson
            image.save()

            messages.success(
                request,
                "Lesson image added successfully.",
            )

            return redirect(
                "admin_dashboard:lesson_detail",
                lesson_id=lesson.id,
            )

    else:
        form = LessonImageForm()

    return render(
        request,
        "admin_dashboard/lesson_image_form.html",
        {
            "form": form,
            "lesson": lesson,
            "lesson_image_form_mode": True,
        },
    )


@admin_required
def lesson_image_edit(request, image_id):
    image = get_object_or_404(
        LessonImage.objects.select_related("lesson"),
        id=image_id,
    )

    if request.method == "POST":
        form = LessonImageForm(
            request.POST,
            request.FILES,
            instance=image,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Lesson image updated successfully.",
            )

            return redirect(
                "admin_dashboard:lesson_detail",
                lesson_id=image.lesson_id,
            )

    else:
        form = LessonImageForm(
            instance=image,
        )

    return render(
        request,
        "admin_dashboard/lesson_image_form.html",
        {
            "form": form,
            "lesson": image.lesson,
            "image": image,
            "lesson_image_form_mode": True,
            "edit_mode": True,
        },
    )


@admin_required
def lesson_image_delete(request, image_id):
    image = get_object_or_404(
        LessonImage.objects.select_related("lesson"),
        id=image_id,
    )

    lesson_id = image.lesson_id

    if request.method == "POST":
        image.delete()

        messages.success(
            request,
            "Lesson image deleted successfully.",
        )

    return redirect(
        "admin_dashboard:lesson_detail",
        lesson_id=lesson_id,
    )


# ============================================================
# LESSON RESOURCES
# ============================================================

@admin_required
def lesson_resource_add(request, lesson_id):
    lesson = get_object_or_404(
        Lesson,
        id=lesson_id,
    )

    if request.method == "POST":
        form = LessonResourceForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            resource = form.save(commit=False)
            resource.lesson = lesson
            resource.save()

            messages.success(
                request,
                "Lesson resource added successfully.",
            )

            return redirect(
                "admin_dashboard:lesson_detail",
                lesson_id=lesson.id,
            )

    else:
        form = LessonResourceForm()

    return render(
        request,
        "admin_dashboard/lesson_resource_form.html",
        {
            "form": form,
            "lesson": lesson,
            "lesson_resource_form_mode": True,
        },
    )


@admin_required
def lesson_resource_edit(request, resource_id):
    resource = get_object_or_404(
        LessonResource.objects.select_related("lesson"),
        id=resource_id,
    )

    if request.method == "POST":
        form = LessonResourceForm(
            request.POST,
            request.FILES,
            instance=resource,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Lesson resource updated successfully.",
            )

            return redirect(
                "admin_dashboard:lesson_detail",
                lesson_id=resource.lesson_id,
            )

    else:
        form = LessonResourceForm(
            instance=resource,
        )

    return render(
        request,
        "admin_dashboard/lesson_resource_form.html",
        {
            "form": form,
            "lesson": resource.lesson,
            "resource": resource,
            "lesson_resource_form_mode": True,
            "edit_mode": True,
        },
    )


@admin_required
def lesson_resource_delete(request, resource_id):
    resource = get_object_or_404(
        LessonResource.objects.select_related("lesson"),
        id=resource_id,
    )

    lesson_id = resource.lesson_id

    if request.method == "POST":
        resource.delete()

        messages.success(
            request,
            "Lesson resource deleted successfully.",
        )

    return redirect(
        "admin_dashboard:lesson_detail",
        lesson_id=lesson_id,
    )
