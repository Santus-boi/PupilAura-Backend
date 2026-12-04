
from django.urls import path

from . import views


app_name = "nursery"


urlpatterns = [
    path("", views.dashboard, name="dashboard"),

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
]
