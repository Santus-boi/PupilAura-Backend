
from django.urls import path

from . import views
from . import library_views


app_name = "nursery"


urlpatterns = [

    # NURSERY WORLD DASHBOARD
    path(
        "",
        views.dashboard,
        name="dashboard",
    ),

    # NURSERY CLASS CATALOGUE AND ENROLLMENT
    path(
        "classes/",
        views.class_catalogue,
        name="class_catalogue",
    ),

    path(
        "classes/<int:class_id>/enroll/",
        views.class_enroll,
        name="class_enroll",
    ),

    # SUBJECT LIBRARY
    path(
        "subjects/",
        library_views.subject_library,
        name="subject_library",
    ),

    # LESSON LIBRARY
    path(
        "lessons/",
        library_views.lesson_library,
        name="lesson_library",
    ),

    # STORY LIBRARY AND STORY DETAIL
    path(
        "stories/",
        library_views.story_library,
        name="story_library",
    ),

    path(
        "stories/<int:story_id>/",
        views.story_detail,
        name="story_detail",
    ),

    # GAME LIBRARY AND GAME DETAIL
    path(
        "games/",
        library_views.game_library,
        name="game_library",
    ),

    path(
        "games/<int:game_id>/",
        views.game_detail,
        name="game_detail",
    ),

    # NURSERY CURRICULUM
    path(
        "curriculum/subject/<int:subject_id>/",
        views.curriculum_subject,
        name="curriculum_subject",
    ),

    path(
        "curriculum/subject/<int:subject_id>/term/<int:term_id>/",
        views.curriculum_term,
        name="curriculum_term",
    ),

    path(
        "curriculum/subject/<int:subject_id>/term/<int:term_id>/week/<int:week_id>/",
        views.curriculum_week,
        name="curriculum_week",
    ),

    path(
        "curriculum/subject/<int:subject_id>/term/<int:term_id>/week/<int:week_id>/lesson/<int:lesson_id>/",
        views.curriculum_lesson,
        name="curriculum_lesson",
    ),
]
