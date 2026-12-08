
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .models import (
    CommunityGroup,
    GroupMembership,
    PrivateConversation,
    StudyBuddyRequest,
)


class GroupChatConsumer(AsyncJsonWebsocketConsumer):
    """
    Secure WebSocket connection for an approved Community group.
    Only active group members can connect.
    """

    async def connect(self):
        self.user = self.scope["user"]
        self.group_slug = self.scope["url_route"]["kwargs"]["slug"]

        if not self.user.is_authenticated:
            await self.close(code=4401)
            return

        group_id = await self.get_active_group_id()

        if not group_id:
            await self.close(code=4403)
            return

        self.room_group_name = f"community_group_{group_id}"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name,
        )

        await self.accept()

    async def disconnect(self, close_code):
        room_group_name = getattr(self, "room_group_name", None)

        if room_group_name:
            await self.channel_layer.group_discard(
                room_group_name,
                self.channel_name,
            )

    @database_sync_to_async
    def get_active_group_id(self):
        membership = (
            GroupMembership.objects
            .filter(
                group__slug=self.group_slug,
                group__review_status=CommunityGroup.ReviewStatus.APPROVED,
                user=self.user,
                status=GroupMembership.Status.ACTIVE,
            )
            .values_list("group_id", flat=True)
            .first()
        )

        return membership

    async def chat_message(self, event):
        """
        Deliver a newly saved group message to connected members.
        """

        await self.send_json({
            "type": "chat_message",
            "message_id": event["message_id"],
            "sender_id": event["sender_id"],
            "sender_name": event["sender_name"],
            "content": event["content"],
            "created_at": event["created_at"],
            "reply_to_id": event.get("reply_to_id"),
            "reply_to_sender": event.get("reply_to_sender", ""),
            "reply_to_content": event.get("reply_to_content", ""),
        })


class PrivateChatConsumer(AsyncJsonWebsocketConsumer):
    """
    Secure WebSocket connection for a private Study Buddy conversation.
    Only accepted conversation participants can connect.
    """

    async def connect(self):
        self.user = self.scope["user"]
        self.conversation_id = self.scope["url_route"]["kwargs"][
            "conversation_id"
        ]

        if not self.user.is_authenticated:
            await self.close(code=4401)
            return

        is_participant = await self.is_authorized_participant()

        if not is_participant:
            await self.close(code=4403)
            return

        self.room_group_name = (
            f"private_conversation_{self.conversation_id}"
        )

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name,
        )

        await self.accept()

    async def disconnect(self, close_code):
        room_group_name = getattr(self, "room_group_name", None)

        if room_group_name:
            await self.channel_layer.group_discard(
                room_group_name,
                self.channel_name,
            )

    @database_sync_to_async
    def is_authorized_participant(self):
        return (
            PrivateConversation.objects
            .filter(
                pk=self.conversation_id,
                buddy_request__status=StudyBuddyRequest.Status.ACCEPTED,
            )
            .filter(
                buddy_request__from_user=self.user
            ).exists()
            or
            PrivateConversation.objects
            .filter(
                pk=self.conversation_id,
                buddy_request__status=StudyBuddyRequest.Status.ACCEPTED,
                buddy_request__to_user=self.user,
            )
            .exists()
        )

    async def chat_message(self, event):
        """
        Deliver a newly saved private message to connected participants.
        """

        await self.send_json({
            "type": "chat_message",
            "message_id": event["message_id"],
            "sender_id": event["sender_id"],
            "sender_name": event["sender_name"],
            "content": event["content"],
            "created_at": event["created_at"],
        })
