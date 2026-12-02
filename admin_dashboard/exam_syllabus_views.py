
from django.contrib import messages
from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from exam_prep.models import (
    ExamSyllabus,
    SyllabusTopic,
    TopicLesson,
)

from .admin_access import admin_required
from .forms import (
    ExamSyllabusForm,
    SyllabusTopicForm,
    TopicLessonForm,
)


# =============================================================
# EXAM SYLLABUS — OVERVIEW
# =============================================================

@admin_required
def exam_syllabi(request):
    syllabi = ExamSyllabus.objects.select_related(
        "year_subject",
        "year_subject__year",
        "year_subject__year__exam",
        "year_subject__subject",
    ).prefetch_related(
        "topics",
    ).order_by(
        "year_subject__year__exam__order",
        "year_subject__year__exam__name",
        "-year_subject__year__year",
        "year_subject__subject__name",
    )

    context = {
        "syllabi": syllabi,
        "total_syllabi": syllabi.count(),
        "published_syllabi": syllabi.filter(published=True).count(),
        "draft_syllabi": syllabi.filter(published=False).count(),
    }

    return render(
        request,
        "admin_dashboard/exam_syllabus/syllabus_list.html",
        context,
    )


# =============================================================
# EXAM SYLLABUS — CREATE
# =============================================================

@admin_required
def exam_syllabus_create(request):
    if request.method == "POST":
        form = ExamSyllabusForm(request.POST)

        if form.is_valid():
            syllabus = form.save()

            messages.success(
                request,
                "Exam syllabus created successfully.",
            )

            return redirect(
                "admin_dashboard:exam_syllabus_detail",
                syllabus_id=syllabus.pk,
            )
    else:
        form = ExamSyllabusForm()

    return render(
        request,
        "admin_dashboard/exam_syllabus/syllabus_form.html",
        {
            "form": form,
            "page_title": "Create Exam Syllabus",
            "submit_label": "Create Syllabus",
        },
    )


# =============================================================
# EXAM SYLLABUS — DETAIL
# =============================================================

@admin_required
def exam_syllabus_detail(request, syllabus_id):
    syllabus = get_object_or_404(
        ExamSyllabus.objects.select_related(
            "year_subject",
            "year_subject__year",
            "year_subject__year__exam",
            "year_subject__subject",
        ).prefetch_related(
            "topics__lessons",
        ),
        pk=syllabus_id,
    )

    topics = syllabus.topics.all().order_by(
        "order",
        "id",
    )

    context = {
        "syllabus": syllabus,
        "topics": topics,
        "total_topics": topics.count(),
        "total_lessons": TopicLesson.objects.filter(
            topic__syllabus=syllabus,
        ).count(),
    }

    return render(
        request,
        "admin_dashboard/exam_syllabus/syllabus_detail.html",
        context,
    )


# =============================================================
# EXAM SYLLABUS — EDIT
# =============================================================

@admin_required
def exam_syllabus_edit(request, syllabus_id):
    syllabus = get_object_or_404(
        ExamSyllabus.objects.select_related(
            "year_subject",
            "year_subject__year",
            "year_subject__subject",
        ),
        pk=syllabus_id,
    )

    if request.method == "POST":
        form = ExamSyllabusForm(
            request.POST,
            instance=syllabus,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Exam syllabus updated successfully.",
            )

            return redirect(
                "admin_dashboard:exam_syllabus_detail",
                syllabus_id=syllabus.pk,
            )
    else:
        form = ExamSyllabusForm(instance=syllabus)

    return render(
        request,
        "admin_dashboard/exam_syllabus/syllabus_form.html",
        {
            "form": form,
            "syllabus": syllabus,
            "page_title": "Edit Exam Syllabus",
            "submit_label": "Save Changes",
        },
    )


# =============================================================
# EXAM SYLLABUS — DELETE
# =============================================================

@admin_required
def exam_syllabus_delete(request, syllabus_id):
    syllabus = get_object_or_404(
        ExamSyllabus.objects.select_related(
            "year_subject",
            "year_subject__year",
            "year_subject__subject",
        ),
        pk=syllabus_id,
    )

    if request.method != "POST":
        messages.error(
            request,
            "Invalid request. Use the delete button to confirm deletion.",
        )
        return redirect(
            "admin_dashboard:exam_syllabus_detail",
            syllabus_id=syllabus.pk,
        )

    try:
        with transaction.atomic():
            syllabus.delete()

        messages.success(
            request,
            "Exam syllabus deleted successfully.",
        )

        return redirect("admin_dashboard:exam_syllabi")

    except ProtectedError:
        messages.error(
            request,
            "This syllabus cannot be deleted because its topics or lessons "
            "are being used by other examination records or student progress. "
            "Remove those dependencies first.",
        )

        return redirect(
            "admin_dashboard:exam_syllabus_detail",
            syllabus_id=syllabus.pk,
        )


# =============================================================
# SYLLABUS TOPICS — LIST
# =============================================================

@admin_required
def syllabus_topics(request, syllabus_id):
    syllabus = get_object_or_404(
        ExamSyllabus.objects.select_related(
            "year_subject",
            "year_subject__year",
            "year_subject__year__exam",
            "year_subject__subject",
        ),
        pk=syllabus_id,
    )

    topics = syllabus.topics.prefetch_related(
        "lessons",
    ).order_by(
        "order",
        "id",
    )

    context = {
        "syllabus": syllabus,
        "topics": topics,
        "total_topics": topics.count(),
    }

    return render(
        request,
        "admin_dashboard/exam_syllabus/topic_list.html",
        context,
    )


# =============================================================
# SYLLABUS TOPICS — CREATE
# =============================================================

@admin_required
def syllabus_topic_create(request, syllabus_id):
    syllabus = get_object_or_404(
        ExamSyllabus,
        pk=syllabus_id,
    )

    if request.method == "POST":
        form = SyllabusTopicForm(request.POST)

        if form.is_valid():
            topic = form.save(commit=False)
            topic.syllabus = syllabus
            topic.save()

            messages.success(
                request,
                "Syllabus topic created successfully.",
            )

            return redirect(
                "admin_dashboard:syllabus_topic_detail",
                topic_id=topic.pk,
            )
    else:
        form = SyllabusTopicForm()

    return render(
        request,
        "admin_dashboard/exam_syllabus/topic_form.html",
        {
            "form": form,
            "syllabus": syllabus,
            "page_title": "Add Syllabus Topic",
            "submit_label": "Create Topic",
        },
    )


# =============================================================
# SYLLABUS TOPICS — DETAIL
# =============================================================

@admin_required
def syllabus_topic_detail(request, topic_id):
    topic = get_object_or_404(
        SyllabusTopic.objects.select_related(
            "syllabus",
            "syllabus__year_subject",
            "syllabus__year_subject__year",
            "syllabus__year_subject__subject",
        ).prefetch_related(
            "lessons",
        ),
        pk=topic_id,
    )

    lessons = topic.lessons.all().order_by(
        "order",
        "id",
    )

    context = {
        "topic": topic,
        "syllabus": topic.syllabus,
        "lessons": lessons,
        "total_lessons": lessons.count(),
    }

    return render(
        request,
        "admin_dashboard/exam_syllabus/topic_detail.html",
        context,
    )


# =============================================================
# SYLLABUS TOPICS — EDIT
# =============================================================

@admin_required
def syllabus_topic_edit(request, topic_id):
    topic = get_object_or_404(
        SyllabusTopic.objects.select_related("syllabus"),
        pk=topic_id,
    )

    if request.method == "POST":
        form = SyllabusTopicForm(
            request.POST,
            instance=topic,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Syllabus topic updated successfully.",
            )

            return redirect(
                "admin_dashboard:syllabus_topic_detail",
                topic_id=topic.pk,
            )
    else:
        form = SyllabusTopicForm(instance=topic)

    return render(
        request,
        "admin_dashboard/exam_syllabus/topic_form.html",
        {
            "form": form,
            "topic": topic,
            "syllabus": topic.syllabus,
            "page_title": "Edit Syllabus Topic",
            "submit_label": "Save Changes",
        },
    )


# =============================================================
# SYLLABUS TOPICS — DELETE
# =============================================================

@admin_required
def syllabus_topic_delete(request, topic_id):
    topic = get_object_or_404(
        SyllabusTopic.objects.select_related("syllabus"),
        pk=topic_id,
    )

    syllabus_id = topic.syllabus_id

    if request.method != "POST":
        messages.error(
            request,
            "Invalid request. Use the delete button to confirm deletion.",
        )
        return redirect(
            "admin_dashboard:syllabus_topic_detail",
            topic_id=topic.pk,
        )

    try:
        with transaction.atomic():
            topic.delete()

        messages.success(
            request,
            "Syllabus topic deleted successfully.",
        )

    except ProtectedError:
        messages.error(
            request,
            "This topic cannot be deleted because its lessons, questions, "
            "resources or student progress are linked to it.",
        )

        return redirect(
            "admin_dashboard:syllabus_topic_detail",
            topic_id=topic.pk,
        )

    return redirect(
        "admin_dashboard:syllabus_topics",
        syllabus_id=syllabus_id,
    )


# =============================================================
# TOPIC LESSONS — CREATE
# =============================================================

@admin_required
def topic_lesson_create(request, topic_id):
    topic = get_object_or_404(
        SyllabusTopic.objects.select_related("syllabus"),
        pk=topic_id,
    )

    if request.method == "POST":
        form = TopicLessonForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.topic = topic
            lesson.save()

            messages.success(
                request,
                "Topic lesson created successfully.",
            )

            return redirect(
                "admin_dashboard:topic_lesson_detail",
                lesson_id=lesson.pk,
            )
    else:
        form = TopicLessonForm()

    return render(
        request,
        "admin_dashboard/exam_syllabus/lesson_form.html",
        {
            "form": form,
            "topic": topic,
            "syllabus": topic.syllabus,
            "page_title": "Add Topic Lesson",
            "submit_label": "Create Lesson",
        },
    )


# =============================================================
# TOPIC LESSONS — DETAIL
# =============================================================

@admin_required
def topic_lesson_detail(request, lesson_id):
    lesson = get_object_or_404(
        TopicLesson.objects.select_related(
            "topic",
            "topic__syllabus",
            "topic__syllabus__year_subject",
            "topic__syllabus__year_subject__year",
            "topic__syllabus__year_subject__subject",
        ),
        pk=lesson_id,
    )

    context = {
        "lesson": lesson,
        "topic": lesson.topic,
        "syllabus": lesson.topic.syllabus,
    }

    return render(
        request,
        "admin_dashboard/exam_syllabus/lesson_detail.html",
        context,
    )


# =============================================================
# TOPIC LESSONS — EDIT
# =============================================================

@admin_required
def topic_lesson_edit(request, lesson_id):
    lesson = get_object_or_404(
        TopicLesson.objects.select_related(
            "topic",
            "topic__syllabus",
        ),
        pk=lesson_id,
    )

    if request.method == "POST":
        form = TopicLessonForm(
            request.POST,
            request.FILES,
            instance=lesson,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Topic lesson updated successfully.",
            )

            return redirect(
                "admin_dashboard:topic_lesson_detail",
                lesson_id=lesson.pk,
            )
    else:
        form = TopicLessonForm(instance=lesson)

    return render(
        request,
        "admin_dashboard/exam_syllabus/lesson_form.html",
        {
            "form": form,
            "lesson": lesson,
            "topic": lesson.topic,
            "syllabus": lesson.topic.syllabus,
            "page_title": "Edit Topic Lesson",
            "submit_label": "Save Changes",
        },
    )


# =============================================================
# TOPIC LESSONS — DELETE
# =============================================================

@admin_required
def topic_lesson_delete(request, lesson_id):
    lesson = get_object_or_404(
        TopicLesson.objects.select_related(
            "topic",
            "topic__syllabus",
        ),
        pk=lesson_id,
    )

    topic_id = lesson.topic_id

    if request.method != "POST":
        messages.error(
            request,
            "Invalid request. Use the delete button to confirm deletion.",
        )
        return redirect(
            "admin_dashboard:topic_lesson_detail",
            lesson_id=lesson.pk,
        )

    try:
        with transaction.atomic():
            lesson.delete()

        messages.success(
            request,
            "Topic lesson deleted successfully.",
        )

    except ProtectedError:
        messages.error(
            request,
            "This lesson cannot be deleted because student progress "
            "or another examination record depends on it.",
        )

        return redirect(
            "admin_dashboard:topic_lesson_detail",
            lesson_id=lesson.pk,
        )

    return redirect(
        "admin_dashboard:syllabus_topic_detail",
        topic_id=topic_id,
    )
