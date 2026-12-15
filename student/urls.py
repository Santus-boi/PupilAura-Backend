
from django.urls import path

from . import views, portal_views, public_views
from .document_library_views import document_library


urlpatterns = [
    # PUBLIC PAGES
    path(
        "about/",
        public_views.about_us,
        name="about_us",
    ),

    path(
        "why-choose-us/",
        public_views.why_choose_us,
        name="why_choose_us",
    ),

    path(
        "contact/",
        public_views.contact_us,
        name="contact_us",
    ),

    # STUDENT DASHBOARD
    path(
        "dashboard/",
        views.dashboard,
        name="student_dashboard",
    ),

    path(
        "courses/",
        views.my_courses,
        name="my_courses",
    ),

    path(
        "progress/",
        views.my_progress,
        name="my_progress",
    ),

    path(
        "assessments/",
        views.assessments,
        name="student_assessments",
    ),

    path(
        "certificates/",
        views.certificates,
        name="student_certificates",
    ),

    path(
        "profile/",
        views.profile,
        name="student_profile",
    ),

    path(
        "settings/",
        views.settings,
        name="student_settings",
    ),

    # DOCUMENT LIBRARY
    path(
        "documents/",
        document_library,
        name="document_library",
    ),

    # CURRICULUM
    path(
        "classes/",
        views.classes,
        name="student_classes",
    ),

    path(
        "classes/<int:class_id>/subjects/",
        views.subjects,
        name="student_subjects",
    ),

    path(
        "subjects/<int:subject_id>/start/",
        views.start_subject,
        name="student_start_subject",
    ),

    path(
        "subjects/<int:subject_id>/terms/",
        views.terms,
        name="student_terms",
    ),

    path(
        "terms/<int:term_id>/weeks/",
        views.weeks,
        name="student_weeks",
    ),

    path(
        "weeks/<int:week_id>/lessons/",
        views.lessons,
        name="student_lessons",
    ),

    # LESSON DETAIL
    path(
        "lessons/<int:lesson_id>/",
        views.lesson_detail,
        name="student_lesson_detail",
    ),

    # COMPLETE LESSON
    path(
        "lessons/<int:lesson_id>/complete/",
        views.complete_lesson,
        name="complete_lesson",
    ),

    # ASSESSMENT RESULT
    path(
        "assessments/<int:attempt_id>/result/",
        views.assessment_result,
        name="student_assessment_result",
    ),

    # STUDENT PORTAL
    path(
        "portal/",
        portal_views.student_portal,
        name="student_portal",
    ),

    # NURSERY WORLD
    path(
        "nursery/",
        portal_views.nursery_world,
        name="nursery_world",
    ),
]
