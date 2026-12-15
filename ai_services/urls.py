
from django.urls import path

from . import tutor_views


app_name = "ai_services"


urlpatterns = [
    path(
        "tutor/",
        tutor_views.tutor_dashboard,
        name="tutor_dashboard",
    ),

    path(
        "tutor/conversations/create/",
        tutor_views.create_tutor_conversation,
        name="create_tutor_conversation",
    ),

    path(
        "tutor/conversations/<uuid:conversation_id>/send/",
        tutor_views.send_tutor_message,
        name="send_tutor_message",
    ),

    path(
        "tutor/conversations/<uuid:conversation_id>/archive/",
        tutor_views.archive_tutor_conversation,
        name="archive_tutor_conversation",
    ),
]
