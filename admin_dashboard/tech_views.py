
from django.contrib import messages
from django.db import IntegrityError
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from tech.models import (
    TechCategory,
    TechCourse,
    TechModule,
    TechLesson,
    TechLessonVideo,
    TechLessonImage,
    TechLessonResource,
)

from .admin_access import admin_required
from .forms import (
    TechCategoryForm,
    TechCourseForm,
    TechModuleForm,
    TechLessonForm,
    TechLessonVideoForm,
    TechLessonImageForm,
    TechLessonResourceForm,
)


# ============================================================
# TECH CATEGORIES
# ============================================================

@admin_required
def tech_categories(request):
    category_list = (
        TechCategory.objects
        .annotate(
            course_count=Count("courses", distinct=True),
        )
        .order_by("order", "name")
    )

    context = {
        "tech_categories": category_list,
        "tech_category_count": TechCategory.objects.count(),
        "published_tech_categories": TechCategory.objects.filter(
            published=True
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/tech_categories.html",
        context,
    )


@admin_required
def tech_category_create(request):
    if request.method == "POST":
        form = TechCategoryForm(request.POST)

        if form.is_valid():
            category = form.save()

            messages.success(
                request,
                f"Tech category '{category.name}' was created successfully.",
            )

            return redirect(
                "admin_dashboard:tech_category_detail",
                category_id=category.id,
            )
    else:
        form = TechCategoryForm()

    return render(
        request,
        "admin_dashboard/tech_category_form.html",
        {
            "form": form,
            "tech_category_form_mode": True,
            "edit_mode": False,
            "title": "Create Tech Category",
        },
    )


@admin_required
def tech_category_detail(request, category_id):
    category = get_object_or_404(
        TechCategory,
        id=category_id,
    )

    courses = (
        category.courses
        .all()
        .order_by("-created_at", "title")
    )

    return render(
        request,
        "admin_dashboard/tech_category_detail.html",
        {
            "category": category,
            "courses": courses,
            "course_count": courses.count(),
        },
    )


@admin_required
def tech_category_edit(request, category_id):
    category = get_object_or_404(
        TechCategory,
        id=category_id,
    )

    if request.method == "POST":
        form = TechCategoryForm(
            request.POST,
            instance=category,
        )

        if form.is_valid():
            category = form.save()

            messages.success(
                request,
                f"Tech category '{category.name}' was updated successfully.",
            )

            return redirect(
                "admin_dashboard:tech_category_detail",
                category_id=category.id,
            )
    else:
        form = TechCategoryForm(instance=category)

    return render(
        request,
        "admin_dashboard/tech_category_form.html",
        {
            "form": form,
            "tech_category": category,
            "tech_category_form_mode": True,
            "edit_mode": True,
            "title": "Edit Tech Category",
        },
    )


@admin_required
def tech_category_delete(request, category_id):
    category = get_object_or_404(
        TechCategory,
        id=category_id,
    )

    if request.method == "POST":
        course_count = category.courses.count()

        if course_count > 0:
            messages.error(
                request,
                (
                    "This tech category cannot be deleted because "
                    f"it still contains {course_count} course(s). "
                    "Delete or move those courses first."
                ),
            )

            return redirect(
                "admin_dashboard:tech_category_detail",
                category_id=category.id,
            )

        try:
            category.delete()

            messages.success(
                request,
                "Tech category deleted successfully.",
            )

        except IntegrityError:
            messages.error(
                request,
                "This tech category cannot be deleted because it is still in use.",
            )

    return redirect("admin_dashboard:tech_categories")


# ============================================================
# TECH COURSES
# ============================================================

@admin_required
def tech_courses(request):
    courses = (
        TechCourse.objects
        .select_related("category")
        .annotate(
            module_count=Count("modules", distinct=True),
            lesson_count=Count(
                "modules__lessons",
                distinct=True,
            ),
        )
        .order_by("-created_at")
    )

    total_tech_courses = courses.count()
    published_tech_courses = courses.filter(published=True).count()
    draft_tech_courses = courses.filter(published=False).count()
    total_tech_modules = TechModule.objects.count()
    total_tech_lessons = TechLesson.objects.count()

    return render(
        request,
        "admin_dashboard/tech_courses.html",
        {
            "courses": courses,
            "total_tech_courses": total_tech_courses,
            "published_tech_courses": published_tech_courses,
            "draft_tech_courses": draft_tech_courses,
            "total_tech_modules": total_tech_modules,
            "total_tech_lessons": total_tech_lessons,
        },
    )


@admin_required
def tech_course_create(request):
    if request.method == "POST":
        form = TechCourseForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            course = form.save()

            messages.success(
                request,
                f'Tech course "{course.title}" was created successfully.',
            )

            return redirect(
                "admin_dashboard:tech_course_detail",
                course_id=course.id,
            )
    else:
        form = TechCourseForm()

    return render(
        request,
        "admin_dashboard/tech_course_form.html",
        {
            "form": form,
            "page_title": "Create Tech Course",
            "form_title": "Create Tech Course",
            "submit_text": "Create Course",
        },
    )


@admin_required
def tech_course_detail(request, course_id):
    course = get_object_or_404(
        TechCourse.objects.select_related("category"),
        id=course_id,
    )

    modules = course.modules.all().order_by("order", "id")

    return render(
        request,
        "admin_dashboard/tech_course_detail.html",
        {
            "course": course,
            "modules": modules,
        },
    )


@admin_required
def tech_course_edit(request, course_id):
    course = get_object_or_404(
        TechCourse,
        id=course_id,
    )

    if request.method == "POST":
        form = TechCourseForm(
            request.POST,
            request.FILES,
            instance=course,
        )

        if form.is_valid():
            course = form.save()

            messages.success(
                request,
                f'Tech course "{course.title}" was updated successfully.',
            )

            return redirect(
                "admin_dashboard:tech_course_detail",
                course_id=course.id,
            )
    else:
        form = TechCourseForm(instance=course)

    return render(
        request,
        "admin_dashboard/tech_course_form.html",
        {
            "form": form,
            "course": course,
            "page_title": "Edit Tech Course",
            "form_title": "Edit Tech Course",
            "submit_text": "Save Changes",
        },
    )


@admin_required
def tech_course_delete(request, course_id):
    course = get_object_or_404(
        TechCourse,
        id=course_id,
    )

    if request.method == "POST":
        course_title = course.title
        course.delete()

        messages.success(
            request,
            f'Tech course "{course_title}" was deleted successfully.',
        )

        return redirect("admin_dashboard:tech_courses")

    modules = course.modules.all().order_by("order", "id")

    return render(
        request,
        "admin_dashboard/tech_course_detail.html",
        {
            "course": course,
            "modules": modules,
            "delete_confirmation": True,
        },
    )


# ============================================================
# TECH MODULES
# ============================================================

@admin_required
def tech_modules(request):
    modules = (
        TechModule.objects
        .select_related("course", "course__category")
        .order_by("course", "order", "id")
    )

    return render(
        request,
        "admin_dashboard/tech_modules.html",
        {"modules": modules},
    )


@admin_required
def tech_module_create(request):
    course_id = request.GET.get("course")

    if request.method == "POST":
        form = TechModuleForm(request.POST)

        if form.is_valid():
            module = form.save()

            messages.success(
                request,
                f'Module "{module.title}" was created successfully.',
            )

            return redirect(
                "admin_dashboard:tech_module_detail",
                module_id=module.id,
            )
    else:
        initial = {}

        if course_id:
            initial["course"] = course_id

        form = TechModuleForm(initial=initial)

    return render(
        request,
        "admin_dashboard/tech_module_form.html",
        {
            "form": form,
            "page_title": "Create Tech Module",
            "form_title": "Create Tech Module",
            "submit_text": "Create Module",
        },
    )


@admin_required
def tech_module_detail(request, module_id):
    module = get_object_or_404(
        TechModule.objects.select_related(
            "course",
            "course__category",
        ),
        id=module_id,
    )

    lessons = module.lessons.all().order_by("order", "id")

    return render(
        request,
        "admin_dashboard/tech_module_detail.html",
        {
            "module": module,
            "lessons": lessons,
        },
    )


@admin_required
def tech_module_edit(request, module_id):
    module = get_object_or_404(
        TechModule,
        id=module_id,
    )

    if request.method == "POST":
        form = TechModuleForm(
            request.POST,
            instance=module,
        )

        if form.is_valid():
            module = form.save()

            messages.success(
                request,
                f'Module "{module.title}" was updated successfully.',
            )

            return redirect(
                "admin_dashboard:tech_module_detail",
                module_id=module.id,
            )
    else:
        form = TechModuleForm(instance=module)

    return render(
        request,
        "admin_dashboard/tech_module_form.html",
        {
            "form": form,
            "module": module,
            "page_title": "Edit Tech Module",
            "form_title": "Edit Tech Module",
            "submit_text": "Save Changes",
        },
    )


@admin_required
def tech_module_delete(request, module_id):
    module = get_object_or_404(
        TechModule,
        id=module_id,
    )

    if request.method == "POST":
        module_title = module.title
        course_id = module.course_id

        module.delete()

        messages.success(
            request,
            f'Module "{module_title}" was deleted successfully.',
        )

        return redirect(
            "admin_dashboard:tech_course_detail",
            course_id=course_id,
        )

    lessons = module.lessons.all().order_by("order", "id")

    return render(
        request,
        "admin_dashboard/tech_module_detail.html",
        {
            "module": module,
            "lessons": lessons,
            "delete_confirmation": True,
        },
    )


# ============================================================
# TECH LESSONS
# ============================================================

@admin_required
def tech_lessons(request):
    tech_lessons = (
        TechLesson.objects
        .select_related(
            "module",
            "module__course",
            "module__course__category",
        )
        .order_by(
            "module__course__title",
            "module__order",
            "order",
            "id",
        )
    )

    total_tech_lessons = TechLesson.objects.count()
    published_tech_lessons = TechLesson.objects.filter(
        published=True
    ).count()
    draft_tech_lessons = TechLesson.objects.filter(
        published=False
    ).count()

    total_tech_content = (
        TechLessonVideo.objects.count()
        + TechLessonImage.objects.count()
        + TechLessonResource.objects.count()
    )

    return render(
        request,
        "admin_dashboard/tech_lessons.html",
        {
            "tech_lessons": tech_lessons,
            "total_tech_lessons": total_tech_lessons,
            "published_tech_lessons": published_tech_lessons,
            "draft_tech_lessons": draft_tech_lessons,
            "total_tech_content": total_tech_content,
        },
    )


@admin_required
def tech_lesson_create(request):
    module_id = request.GET.get("module")

    if request.method == "POST":
        form = TechLessonForm(request.POST)

        if form.is_valid():
            lesson = form.save()

            messages.success(
                request,
                f'Lesson "{lesson.title}" was created successfully.',
            )

            return redirect(
                "admin_dashboard:tech_lesson_detail",
                lesson_id=lesson.id,
            )
    else:
        initial = {}

        if module_id:
            initial["module"] = module_id

        form = TechLessonForm(initial=initial)

    return render(
        request,
        "admin_dashboard/tech_lesson_form.html",
        {
            "form": form,
            "page_title": "Create Tech Lesson",
            "form_title": "Create Tech Lesson",
            "submit_text": "Create Lesson",
        },
    )


@admin_required
def tech_lesson_detail(request, lesson_id):
    lesson = get_object_or_404(
        TechLesson.objects.select_related(
            "module",
            "module__course",
            "module__course__category",
        ),
        id=lesson_id,
    )

    videos = lesson.videos.all().order_by("order", "id")
    images = lesson.images.all().order_by("order", "id")
    resources = lesson.resources.all().order_by("order", "id")
    quiz = getattr(lesson, "quiz", None)

    return render(
        request,
        "admin_dashboard/tech_lesson_detail.html",
        {
            "lesson": lesson,
            "videos": videos,
            "images": images,
            "resources": resources,
            "quiz": quiz,
        },
    )


@admin_required
def tech_lesson_edit(request, lesson_id):
    lesson = get_object_or_404(
        TechLesson,
        id=lesson_id,
    )

    if request.method == "POST":
        form = TechLessonForm(
            request.POST,
            instance=lesson,
        )

        if form.is_valid():
            lesson = form.save()

            messages.success(
                request,
                f'Lesson "{lesson.title}" was updated successfully.',
            )

            return redirect(
                "admin_dashboard:tech_lesson_detail",
                lesson_id=lesson.id,
            )
    else:
        form = TechLessonForm(instance=lesson)

    return render(
        request,
        "admin_dashboard/tech_lesson_form.html",
        {
            "form": form,
            "lesson": lesson,
            "page_title": "Edit Tech Lesson",
            "form_title": "Edit Tech Lesson",
            "submit_text": "Save Changes",
        },
    )


@admin_required
def tech_lesson_delete(request, lesson_id):
    lesson = get_object_or_404(
        TechLesson,
        id=lesson_id,
    )

    if request.method == "POST":
        lesson_title = lesson.title
        module_id = lesson.module_id

        lesson.delete()

        messages.success(
            request,
            f'Lesson "{lesson_title}" was deleted successfully.',
        )

        return redirect(
            "admin_dashboard:tech_module_detail",
            module_id=module_id,
        )

    videos = lesson.videos.all().order_by("order", "id")
    images = lesson.images.all().order_by("order", "id")
    resources = lesson.resources.all().order_by("order", "id")
    quiz = getattr(lesson, "quiz", None)

    return render(
        request,
        "admin_dashboard/tech_lesson_detail.html",
        {
            "lesson": lesson,
            "videos": videos,
            "images": images,
            "resources": resources,
            "quiz": quiz,
            "delete_confirmation": True,
        },
    )


# ============================================================
# TECH LESSON VIDEOS
# ============================================================

@admin_required
def tech_lesson_video_create(request, lesson_id):
    lesson = get_object_or_404(
        TechLesson.objects.select_related(
            "module",
            "module__course",
        ),
        id=lesson_id,
    )

    if request.method == "POST":
        form = TechLessonVideoForm(request.POST)

        if form.is_valid():
            video = form.save(commit=False)
            video.lesson = lesson
            video.save()

            messages.success(
                request,
                f'Video "{video.title}" was added successfully.',
            )

            return redirect(
                "admin_dashboard:tech_lesson_detail",
                lesson_id=lesson.id,
            )
    else:
        form = TechLessonVideoForm()

    return render(
        request,
        "admin_dashboard/tech_lesson_video_form.html",
        {
            "form": form,
            "lesson": lesson,
            "page_title": "Add Lesson Video",
            "form_title": "Add Lesson Video",
            "submit_text": "Add Video",
        },
    )


@admin_required
def tech_lesson_video_edit(request, video_id):
    video = get_object_or_404(
        TechLessonVideo.objects.select_related(
            "lesson",
            "lesson__module",
            "lesson__module__course",
        ),
        id=video_id,
    )

    if request.method == "POST":
        form = TechLessonVideoForm(
            request.POST,
            instance=video,
        )

        if form.is_valid():
            video = form.save()

            messages.success(
                request,
                f'Video "{video.title}" was updated successfully.',
            )

            return redirect(
                "admin_dashboard:tech_lesson_detail",
                lesson_id=video.lesson_id,
            )
    else:
        form = TechLessonVideoForm(instance=video)

    return render(
        request,
        "admin_dashboard/tech_lesson_video_form.html",
        {
            "form": form,
            "lesson": video.lesson,
            "video": video,
            "page_title": "Edit Lesson Video",
            "form_title": "Edit Lesson Video",
            "submit_text": "Save Changes",
        },
    )


@admin_required
def tech_lesson_video_delete(request, video_id):
    video = get_object_or_404(
        TechLessonVideo.objects.select_related(
            "lesson",
            "lesson__module",
            "lesson__module__course",
        ),
        id=video_id,
    )

    lesson_id = video.lesson_id
    video_title = video.title

    if request.method == "POST":
        video.delete()

        messages.success(
            request,
            f'Video "{video_title}" was deleted successfully.',
        )

        return redirect(
            "admin_dashboard:tech_lesson_detail",
            lesson_id=lesson_id,
        )

    lesson = video.lesson

    return render(
        request,
        "admin_dashboard/tech_lesson_detail.html",
        {
            "lesson": lesson,
            "videos": lesson.videos.all().order_by("order", "id"),
            "images": lesson.images.all().order_by("order", "id"),
            "resources": lesson.resources.all().order_by("order", "id"),
            "quiz": getattr(lesson, "quiz", None),
            "video_delete_confirmation": True,
            "video_to_delete": video,
        },
    )


# ============================================================
# TECH LESSON IMAGES
# ============================================================

@admin_required
def tech_lesson_image_create(request, lesson_id):
    lesson = get_object_or_404(
        TechLesson.objects.select_related(
            "module",
            "module__course",
            "module__course__category",
        ),
        id=lesson_id,
    )

    if request.method == "POST":
        form = TechLessonImageForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            image = form.save(commit=False)
            image.lesson = lesson
            image.save()

            messages.success(
                request,
                f'Image "{image.title}" was added successfully.',
            )

            return redirect(
                "admin_dashboard:tech_lesson_detail",
                lesson_id=lesson.id,
            )
    else:
        form = TechLessonImageForm()

    return render(
        request,
        "admin_dashboard/tech_lesson_image_form.html",
        {
            "form": form,
            "lesson": lesson,
            "page_title": "Add Lesson Image",
            "form_title": "Add Lesson Image",
            "submit_text": "Add Image",
        },
    )


@admin_required
def tech_lesson_image_edit(request, image_id):
    image = get_object_or_404(
        TechLessonImage.objects.select_related(
            "lesson",
            "lesson__module",
            "lesson__module__course",
            "lesson__module__course__category",
        ),
        id=image_id,
    )

    lesson = image.lesson

    if request.method == "POST":
        form = TechLessonImageForm(
            request.POST,
            request.FILES,
            instance=image,
        )

        if form.is_valid():
            image = form.save()

            messages.success(
                request,
                f'Image "{image.title}" was updated successfully.',
            )

            return redirect(
                "admin_dashboard:tech_lesson_detail",
                lesson_id=lesson.id,
            )
    else:
        form = TechLessonImageForm(instance=image)

    return render(
        request,
        "admin_dashboard/tech_lesson_image_form.html",
        {
            "form": form,
            "lesson": lesson,
            "image": image,
            "page_title": "Edit Lesson Image",
            "form_title": "Edit Lesson Image",
            "submit_text": "Save Changes",
        },
    )


@admin_required
def tech_lesson_image_delete(request, image_id):
    image = get_object_or_404(
        TechLessonImage.objects.select_related(
            "lesson",
            "lesson__module",
            "lesson__module__course",
        ),
        id=image_id,
    )

    lesson = image.lesson

    if request.method == "POST":
        image_title = image.title
        image.delete()

        messages.success(
            request,
            f'Image "{image_title}" was deleted successfully.',
        )

        return redirect(
            "admin_dashboard:tech_lesson_detail",
            lesson_id=lesson.id,
        )

    videos = lesson.videos.all().order_by("order", "id")
    images = lesson.images.all().order_by("order", "id")
    resources = lesson.resources.all().order_by("order", "id")
    quiz = getattr(lesson, "quiz", None)

    return render(
        request,
        "admin_dashboard/tech_lesson_detail.html",
        {
            "lesson": lesson,
            "videos": videos,
            "images": images,
            "resources": resources,
            "quiz": quiz,
            "delete_image": image,
        },
    )


# ============================================================
# TECH LESSON RESOURCES
# ============================================================

@admin_required
def tech_lesson_resource_create(request, lesson_id):
    lesson = get_object_or_404(
        TechLesson.objects.select_related(
            "module",
            "module__course",
        ),
        id=lesson_id,
    )

    if request.method == "POST":
        form = TechLessonResourceForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            resource = form.save(commit=False)
            resource.lesson = lesson
            resource.save()

            messages.success(
                request,
                "Resource added successfully.",
            )

            return redirect(
                "admin_dashboard:tech_lesson_detail",
                lesson_id=lesson.id,
            )
    else:
        form = TechLessonResourceForm()

    return render(
        request,
        "admin_dashboard/tech_lesson_resource_form.html",
        {
            "form": form,
            "lesson": lesson,
            "resource": None,
            "title": "Add Resource",
        },
    )


@admin_required
def tech_lesson_resource_edit(request, resource_id):
    resource = get_object_or_404(
        TechLessonResource.objects.select_related(
            "lesson",
            "lesson__module",
            "lesson__module__course",
        ),
        id=resource_id,
    )

    if request.method == "POST":
        form = TechLessonResourceForm(
            request.POST,
            request.FILES,
            instance=resource,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Resource updated successfully.",
            )

            return redirect(
                "admin_dashboard:tech_lesson_detail",
                lesson_id=resource.lesson.id,
            )
    else:
        form = TechLessonResourceForm(instance=resource)

    return render(
        request,
        "admin_dashboard/tech_lesson_resource_form.html",
        {
            "form": form,
            "lesson": resource.lesson,
            "resource": resource,
            "title": "Edit Resource",
        },
    )


@admin_required
def tech_lesson_resource_delete(request, resource_id):
    resource = get_object_or_404(
        TechLessonResource.objects.select_related(
            "lesson",
            "lesson__module",
            "lesson__module__course",
        ),
        id=resource_id,
    )

    lesson = resource.lesson
    lesson_id = lesson.id

    if request.method == "POST":
        resource_title = resource.title
        resource.delete()

        messages.success(
            request,
            f'Resource "{resource_title}" was deleted successfully.',
        )

        return redirect(
            "admin_dashboard:tech_lesson_detail",
            lesson_id=lesson_id,
        )

    videos = lesson.videos.all().order_by("order", "id")
    images = lesson.images.all().order_by("order", "id")
    resources = lesson.resources.all().order_by("order", "id")
    quiz = getattr(lesson, "quiz", None)

    return render(
        request,
        "admin_dashboard/tech_lesson_detail.html",
        {
            "lesson": lesson,
            "videos": videos,
            "images": images,
            "resources": resources,
            "quiz": quiz,
            "resource_delete_confirmation": True,
            "resource_to_delete": resource,
        },
    )
