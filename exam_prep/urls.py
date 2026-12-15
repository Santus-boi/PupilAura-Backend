
from django.urls import path

from . import views

app_name = "exam_prep"

urlpatterns = [
    # Main exam pages
    path("", views.exam_home, name="home"),
path(
    "resources/<slug:resource_type>/",
    views.resource_directory,
    name="resource_directory",
),

path(
    "resources/<slug:resource_type>/exam/<int:exam_id>/",
    views.resource_directory,
    name="resource_directory_exam",
),

    path("exam/<int:exam_id>/", views.exam_detail, name="exam_detail"),
     
    path(
        "practice/subject/<int:subject_id>/resources/<slug:resource_type>/",
        views.subject_resources,
        name="subject_resources",
    ),


    # Separate learning paths
    path(
        "exam/<int:exam_id>/practice/",
        views.exam_practice,
        name="exam_practice",
    ),
    path(
        "exam/<int:exam_id>/preparation/",
        views.exam_preparation,
        name="exam_preparation",
    ),

    # Practice path
    path(
        "practice/subject/<int:subject_id>/",
        views.subject_detail,
        name="subject_detail",
    ),
    path(
        "practice/subject/<int:subject_id>/year/<int:year_id>/",
        views.year_detail,
        name="year_detail",
    ),

    # Preparation path
    path(
        "preparation/subject/<int:subject_id>/",
        views.preparation_subject,
        name="preparation_subject",
    ),
    path(
        "preparation/subject/<int:subject_id>/year/<int:year_id>/",
        views.preparation_year,
        name="preparation_year",
    ),
    path(
        "preparation/topic/<int:topic_id>/",
        views.preparation_topic,
        name="preparation_topic",
    ),
    path(
        "preparation/lesson/<int:lesson_id>/",
        views.preparation_lesson,
        name="preparation_lesson",
    ),

    # Existing resources and CBT system
    path(
        "resource/<int:resource_id>/",
        views.resource_detail,
        name="resource_detail",
    ),
    path(
        "resource/<int:resource_id>/start/",
        views.start_test,
        name="start_test",
    ),
    path(
        "attempt/<int:attempt_id>/submit/",
        views.submit_test,
        name="submit_test",
    ),
    path(
        "attempt/<int:attempt_id>/result/",
        views.result,
        name="result",
    ),
    path("history/", views.attempt_history, name="history"),
]
