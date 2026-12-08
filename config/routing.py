
from django.urls import path

from community.consumers import (
    GroupChatConsumer,
    PrivateChatConsumer,
)


websocket_urlpatterns = [
    # Community group messaging
    path(
        "ws/community/group/<slug:slug>/",
        GroupChatConsumer.as_asgi(),
        name="group_chat_websocket",
    ),

    # Private Study Buddy messaging
    path(
        "ws/community/private/<int:conversation_id>/",
        PrivateChatConsumer.as_asgi(),
        name="private_chat_websocket",
    ),
]
