
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import NurseryCurriculumLesson, NurserySubject

from .views import (
    _get_enrolled_classes,
    _get_selected_class,
    _get_class_stories,
    _get_class_games,
)


@login_required
def subject_library(request):
    """Display subjects belonging to the learner's selected class."""

    enrolled_classes = _get_enrolled_classes(request.user)

    nursery_class = _get_selected_class(
        request,
        enrolled_classes,
    )

    subjects = NurserySubject.objects.none()

    if nursery_class:
        subjects = (
            NurserySubject.objects
            .filter(
                nursery_class=nursery_class,
                is_active=True,
            )
            .prefetch_related("terms")
            .order_by("order", "name")
        )

    return render(
        request,
        "nursery/subject_library.html",
        {
            "nursery_class": nursery_class,
            "enrolled_classes": enrolled_classes,
            "subjects": subjects,
        },
    )


@login_required
def lesson_library(request):
    """Display published lessons for the selected enrolled class."""

    enrolled_classes = _get_enrolled_classes(request.user)

    nursery_class = _get_selected_class(
        request,
        enrolled_classes,
    )

    lessons = NurseryCurriculumLesson.objects.none()

    if nursery_class:
        lessons = (
            NurseryCurriculumLesson.objects
            .filter(
                nursery_week__nursery_term__nursery_subject__nursery_class=nursery_class,
                nursery_week__nursery_term__nursery_subject__is_active=True,
                published=True,
            )
            .select_related(
                "nursery_week",
                "nursery_week__nursery_term",
                "nursery_week__nursery_term__nursery_subject",
            )
            .order_by(
                "nursery_week__nursery_term__order",
                "nursery_week__nursery_term__nursery_subject__order",
                "nursery_week__number",
                "order",
            )
        )

    return render(
        request,
        "nursery/lesson_library.html",
        {
            "nursery_class": nursery_class,
            "enrolled_classes": enrolled_classes,
            "lessons": lessons,
        },
    )


@login_required
def story_library(request):
    """Display all stories accessible to the learner."""

    enrolled_classes = _get_enrolled_classes(request.user)

    stories = _get_class_stories(enrolled_classes)

    return render(
        request,
        "nursery/story_library.html",
        {
            "stories": stories,
        },
    )


@login_required
def game_library(request):
    """Display all games accessible to the learner."""

    enrolled_classes = _get_enrolled_classes(request.user)

    games = _get_class_games(enrolled_classes)

    return render(
        request,
        "nursery/game_library.html",
        {
            "games": games,
        },
    )
