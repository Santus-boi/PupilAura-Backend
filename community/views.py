import logging
from django.http import JsonResponse
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.utils import timezone
from django.db import transaction
from django.db.models import Q, Prefetch
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import (
    CommunityGroupForm,
    GroupPostForm,
    GroupCommentForm,
    StudyBuddyProfileForm,
    StudyBuddyRequestForm,
)

from .models import (
    CommunityGroup,
    GroupMembership,
    GroupPost,
    GroupComment,
    ChatMessage,
    ChatMessageReaction,
    StudyBuddyProfile,
    StudyBuddyRequest,
    PrivateConversation,
    PrivateMessage,
)

logger = logging.getLogger(__name__)


def broadcast_chat_event(room_name, event):
    """
    Broadcast a saved message to connected WebSocket clients.
    Database saving must not fail if broadcasting is temporarily unavailable.
    """
    channel_layer = get_channel_layer()

    if channel_layer is None:
        return

    try:
        async_to_sync(channel_layer.group_send)(
            room_name,
            event,
        )
    except Exception:
        logger.exception("Failed to broadcast community chat message.")

# ==========================================================
# PERMISSION HELPERS
# ==========================================================

def is_student(user):
    return (
        user.is_authenticated
        and getattr(user, "role", None) == "student"
    )


def is_admin(user):
    return (
        user.is_authenticated
        and (
            getattr(user, "role", None) == "admin"
            or user.is_staff
            or user.is_superuser
        )
    )


def can_manage_group_memberships(group, user):
    if is_admin(user):
        return True

    return GroupMembership.objects.filter(
        group=group,
        user=user,
        role=GroupMembership.Role.CARETAKER,
        status=GroupMembership.Status.ACTIVE,
    ).exists()


def active_membership(group, user):
    return GroupMembership.objects.filter(
        group=group,
        user=user,
        status=GroupMembership.Status.ACTIVE,
    ).exists()


def get_approved_group(slug):
    return get_object_or_404(
        CommunityGroup,
        slug=slug,
        review_status=CommunityGroup.ReviewStatus.APPROVED,
    )


def require_active_group_member(request, group):
    if not is_student(request.user):
        return False

    return active_membership(group, request.user)


def student_required(request):
    """
    Shared student-access check.
    """
    if not is_student(request.user):
        messages.error(
            request,
            "You must be logged in as a student to access this section.",
        )
        return False

    return True


# ==========================================================
# COMMUNITY DASHBOARD
# ==========================================================

@login_required
def community_dashboard(request):
    if not student_required(request):
        return redirect("/")

    user = request.user

    active_memberships = (
        GroupMembership.objects
        .filter(
            user=user,
            status=GroupMembership.Status.ACTIVE,
        )
        .select_related("group")
        .order_by("-joined_at")
    )

    joined_group_ids = list(
        active_memberships.values_list("group_id", flat=True)
    )

    managed_group_ids = CommunityGroup.objects.filter(
        created_by=user
    ).values_list("id", flat=True)

    caretaker_group_ids = GroupMembership.objects.filter(
        user=user,
        role=GroupMembership.Role.CARETAKER,
        status=GroupMembership.Status.ACTIVE,
    ).values_list("group_id", flat=True)

    pending_requests_count = (
        GroupMembership.objects
        .filter(
            group_id__in=list(managed_group_ids) + list(caretaker_group_ids),
            status=GroupMembership.Status.PENDING,
            role=GroupMembership.Role.MEMBER,
        )
        .exclude(user=user)
        .count()
    )

    available_groups = (
        CommunityGroup.objects
        .filter(
            review_status=CommunityGroup.ReviewStatus.APPROVED,
        )
        .exclude(
            memberships__user=user,
        )
        .select_related(
            "created_by",
            "school_class",
            "exam",
            "exam_subject",
            "tech_course",
        )
        .order_by("-created_at")
    )

    available_groups_count = available_groups.count()
    recommended_groups = available_groups[:6]

    if joined_group_ids:
        discussions_count = GroupPost.objects.filter(
            group_id__in=joined_group_ids
        ).count()

        comments_count = GroupComment.objects.filter(
            post__group_id__in=joined_group_ids
        ).count()

        messages_count = ChatMessage.objects.filter(
            group_id__in=joined_group_ids
        ).count()

        recent_posts = list(
            GroupPost.objects
            .filter(group_id__in=joined_group_ids)
            .select_related("author", "group")
            .order_by("-created_at")[:5]
        )

        recent_messages = list(
            ChatMessage.objects
            .filter(group_id__in=joined_group_ids)
            .select_related("sender", "group")
            .order_by("-created_at")[:5]
        )

    else:
        discussions_count = 0
        comments_count = 0
        messages_count = 0
        recent_posts = []
        recent_messages = []

    recent_activity = []

    for post in recent_posts:
        post.activity_type = "discussion"
        post.activity_group = post.group
        post.activity_author = post.author
        recent_activity.append(post)

    for chat_message in recent_messages:
        chat_message.activity_type = "message"
        chat_message.activity_group = chat_message.group
        chat_message.activity_author = chat_message.sender
        recent_activity.append(chat_message)

    recent_activity.sort(
        key=lambda item: item.created_at,
        reverse=True,
    )

    recent_activity = recent_activity[:8]

    created_groups = (
        CommunityGroup.objects
        .filter(created_by=user)
        .order_by("-created_at")[:5]
    )

    context = {
        "nav_active": "dashboard",
        "active_memberships": active_memberships[:6],
        "joined_groups_count": len(joined_group_ids),
        "created_groups": created_groups,
        "created_groups_count": CommunityGroup.objects.filter(
            created_by=user
        ).count(),
        "pending_requests_count": pending_requests_count,
        "available_groups": recommended_groups,
        "available_groups_count": available_groups_count,
        "discussions_count": discussions_count,
        "comments_count": comments_count,
        "messages_count": messages_count,
        "recent_activity": recent_activity,
    }

    return render(
        request,
        "community/dashboard.html",
        context,
    )


# ==========================================================
# COMMUNITY HOMEPAGE
# ==========================================================

@login_required
def community_home(request):
    if not student_required(request):
        return redirect("/")

    return redirect("community:private_message_inbox")

# ==========================================================
# CREATE COMMUNITY GROUP
# ==========================================================

@login_required
def create_group(request):
    if not student_required(request):
        return redirect("/")

    if request.method == "POST":
        form = CommunityGroupForm(
            request.POST,
            student=request.user,
        )

        if form.is_valid():
            try:
                with transaction.atomic():
                    group = form.save(commit=False)

                    group.created_by = request.user
                    group.review_status = (
                        CommunityGroup.ReviewStatus.PENDING
                    )
                    group.reviewed_by = None
                    group.reviewed_at = None

                    if not group.slug:
                        base_slug = (
                            slugify(group.name) or "community-group"
                        )
                        slug = base_slug
                        counter = 1

                        while CommunityGroup.objects.filter(
                            slug=slug
                        ).exists():
                            counter += 1
                            slug = f"{base_slug}-{counter}"

                        group.slug = slug

                    group.full_clean()
                    group.save()

                    GroupMembership.objects.get_or_create(
                        group=group,
                        user=request.user,
                        defaults={
                            "role": GroupMembership.Role.MEMBER,
                            "status": GroupMembership.Status.ACTIVE,
                        },
                    )

                messages.success(
                    request,
                    "Your group has been submitted for administrative review.",
                )

                return redirect("community:private_message_inbox")

            except ValidationError as error:
                if hasattr(error, "message_dict"):
                    for field, errors in error.message_dict.items():
                        if field in form.fields:
                            for error_message in errors:
                                form.add_error(
                                    field,
                                    error_message,
                                )
                        else:
                            for error_message in errors:
                                form.add_error(
                                    None,
                                    error_message,
                                )
                else:
                    for error_message in error.messages:
                        form.add_error(None, error_message)

    else:
        form = CommunityGroupForm(student=request.user)

    return render(
        request,
        "community/create_group.html",
        {
            "form": form,
            "nav_active": "community",
        },
    )


# ==========================================================
# MY GROUPS
# ==========================================================

@login_required
def my_groups(request):
    """
    Keep the old URL working while directing users
    to the unified inbox.
    """
    return redirect("community:private_message_inbox")


@login_required
def community_details(request, item_type, identifier):
    """
    Shared details page for Community Groups and Study Buddy profiles.
    The item_type determines which details are loaded.
    """
    if not student_required(request):
        return redirect("/")

    # ======================================================
    # GROUP DETAILS
    # ======================================================
    if item_type == "group":
        group = get_approved_group(identifier)

        membership = GroupMembership.objects.filter(
            group=group,
            user=request.user,
        ).first()

        is_member = (
            membership is not None
            and membership.status == GroupMembership.Status.ACTIVE
        )

        can_manage_memberships = can_manage_group_memberships(
            group,
            request.user,
        )

        pending_memberships = GroupMembership.objects.none()
        active_memberships = GroupMembership.objects.none()

        if can_manage_memberships:
            pending_memberships = (
                GroupMembership.objects
                .filter(
                    group=group,
                    status=GroupMembership.Status.PENDING,
                    role=GroupMembership.Role.MEMBER,
                )
                .select_related("user")
                .order_by("joined_at")
            )

            active_memberships = (
                GroupMembership.objects
                .filter(
                    group=group,
                    status=GroupMembership.Status.ACTIVE,
                    role=GroupMembership.Role.MEMBER,
                )
                .select_related("user")
                .order_by("joined_at")
            )

        posts = (
            GroupPost.objects
            .filter(group=group)
            .select_related("author")
            .prefetch_related(
                Prefetch(
                    "comments",
                    queryset=GroupComment.objects.select_related("author"),
                )
            )
            .order_by("-created_at")
            if is_member
            else GroupPost.objects.none()
        )

        return render(
            request,
            "community/details.html",
            {
                "details_type": "group",
                "group": group,
                "membership": membership,
                "is_member": is_member,
                "posts": posts,
                "post_form": GroupPostForm(),
                "comment_form": GroupCommentForm(),
                "can_manage_memberships": can_manage_memberships,
                "pending_memberships": pending_memberships,
                "active_memberships": active_memberships,
                "member_count": GroupMembership.objects.filter(
                    group=group,
                    status=GroupMembership.Status.ACTIVE,
                ).count(),
                "nav_active": "messages",
            },
        )

    # ======================================================
    # STUDY BUDDY DETAILS
    # ======================================================
    if item_type == "study-buddy":
        try:
            user_id = int(identifier)
        except (TypeError, ValueError):
            return redirect("community:study_buddy_discover")

        profile = get_object_or_404(
            StudyBuddyProfile.objects.select_related("user"),
            user_id=user_id,
            user__role="student",
        )

        # Other students can only view discoverable profiles.
        if (
            not profile.is_discoverable
            and profile.user_id != request.user.id
        ):
            return redirect("community:study_buddy_discover")

        existing_request = (
            StudyBuddyRequest.objects
            .filter(
                Q(
                    from_user=request.user,
                    to_user=profile.user,
                )
                | Q(
                    from_user=profile.user,
                    to_user=request.user,
                ),
                status__in=[
                    StudyBuddyRequest.Status.PENDING,
                    StudyBuddyRequest.Status.ACCEPTED,
                ],
            )
            .select_related("from_user", "to_user")
            .first()
        )

        sender_profile = StudyBuddyProfile.objects.filter(
            user=request.user,
            is_discoverable=True,
        ).first()

        can_send_request = (
            profile.user_id != request.user.id
            and sender_profile is not None
            and existing_request is None
        )

        return render(
            request,
            "community/details.html",
            {
                "details_type": "study-buddy",
                "profile": profile,
                "existing_request": existing_request,
                "can_send_request": can_send_request,
                "request_form": StudyBuddyRequestForm(),
                "nav_active": "study_buddies",
            },
        )

    return redirect("community:private_message_inbox")


# ==========================================================
# GROUP DETAILS
# ==========================================================

@login_required
def group_detail(request, slug):
    if not student_required(request):
        return redirect("/")

    group = get_object_or_404(
        CommunityGroup.objects.select_related(
            "created_by",
            "school_class",
            "exam",
            "exam_subject",
            "tech_course",
        ),
        slug=slug,
        review_status=CommunityGroup.ReviewStatus.APPROVED,
    )

    membership = GroupMembership.objects.filter(
        group=group,
        user=request.user,
    ).first()

    is_member = (
        membership is not None
        and membership.status == GroupMembership.Status.ACTIVE
    )

    can_manage_memberships = can_manage_group_memberships(
        group,
        request.user,
    )

    pending_memberships = GroupMembership.objects.none()
    active_memberships = GroupMembership.objects.none()

    if can_manage_memberships:
        pending_memberships = (
            GroupMembership.objects
            .filter(
                group=group,
                status=GroupMembership.Status.PENDING,
                role=GroupMembership.Role.MEMBER,
            )
            .select_related("user")
            .order_by("joined_at")
        )

        active_memberships = (
            GroupMembership.objects
            .filter(
                group=group,
                status=GroupMembership.Status.ACTIVE,
                role=GroupMembership.Role.MEMBER,
            )
            .select_related("user")
            .order_by("joined_at")
        )

    posts = (
        GroupPost.objects
        .filter(group=group)
        .select_related("author")
        .prefetch_related(
            Prefetch(
                "comments",
                queryset=GroupComment.objects.select_related("author"),
            )
        )
        .order_by("-created_at")
        if is_member
        else GroupPost.objects.none()
    )

    return render(
        request,
        "community/group_detail.html",
        {
            "group": group,
            "membership": membership,
            "is_member": is_member,
            "posts": posts,
            "post_form": GroupPostForm(),
            "comment_form": GroupCommentForm(),
            "can_manage_memberships": can_manage_memberships,
            "pending_memberships": pending_memberships,
            "active_memberships": active_memberships,
            "nav_active": "community",
        },
    )


# ==========================================================
# REQUEST TO JOIN A GROUP
# ==========================================================

@login_required
@require_POST
def request_to_join(request, slug):
    if not student_required(request):
        return redirect("/")

    group = get_approved_group(slug)

    membership, created = GroupMembership.objects.get_or_create(
        group=group,
        user=request.user,
        defaults={
            "role": GroupMembership.Role.MEMBER,
            "status": GroupMembership.Status.PENDING,
        },
    )

    if created:
        messages.success(
            request,
            "Your request to join this group has been submitted.",
        )

    elif membership.status == GroupMembership.Status.PENDING:
        messages.info(
            request,
            "Your membership request is still awaiting approval.",
        )

    elif membership.status == GroupMembership.Status.ACTIVE:
        messages.info(
            request,
            "You are already a member of this group.",
        )

    else:
        messages.warning(
            request,
            "You cannot request membership in this group at the moment.",
        )

    return redirect("community:group_detail", slug=slug)


# ==========================================================
# MANAGE GROUP MEMBERSHIPS
# ==========================================================

@login_required
@require_POST
def manage_membership(request, slug, membership_id, action):
    if not is_student(request.user) and not is_admin(request.user):
        return redirect("/")

    group = get_approved_group(slug)

    if not can_manage_group_memberships(group, request.user):
        messages.error(
            request,
            "You are not authorized to manage this group's memberships.",
        )
        return redirect("community:group_detail", slug=slug)

    membership = get_object_or_404(
        GroupMembership.objects.select_related("user"),
        pk=membership_id,
        group=group,
    )

    if not is_admin(request.user):
        if (
            membership.user_id == request.user.id
            or membership.user_id == group.created_by_id
            or membership.role == GroupMembership.Role.CARETAKER
        ):
            messages.error(
                request,
                "You cannot manage this membership.",
            )
            return redirect("community:group_detail", slug=slug)

    if action == "approve":
        if membership.status != GroupMembership.Status.PENDING:
            messages.warning(
                request,
                "This request is no longer pending.",
            )
        else:
            membership.status = GroupMembership.Status.ACTIVE
            membership.reviewed_by = request.user
            membership.reviewed_at = timezone.now()

            membership.save(
                update_fields=[
                    "status",
                    "reviewed_by",
                    "reviewed_at",
                    "updated_at",
                ]
            )

            messages.success(request, "Membership approved.")

    elif action == "reject":
        if membership.status != GroupMembership.Status.PENDING:
            messages.warning(
                request,
                "Only pending requests can be rejected.",
            )
        else:
            membership.status = GroupMembership.Status.REJECTED
            membership.reviewed_by = request.user
            membership.reviewed_at = timezone.now()

            membership.save(
                update_fields=[
                    "status",
                    "reviewed_by",
                    "reviewed_at",
                    "updated_at",
                ]
            )

            messages.success(
                request,
                "Membership request rejected.",
            )

    elif action == "ban":
        if membership.status != GroupMembership.Status.ACTIVE:
            messages.warning(
                request,
                "Only active members can be restricted.",
            )
        else:
            membership.status = GroupMembership.Status.BANNED
            membership.reviewed_by = request.user
            membership.reviewed_at = timezone.now()

            membership.save(
                update_fields=[
                    "status",
                    "reviewed_by",
                    "reviewed_at",
                    "updated_at",
                ]
            )

            messages.success(
                request,
                "Member has been restricted.",
            )

    else:
        messages.error(request, "Invalid membership action.")

    return redirect("community:group_detail", slug=slug)


# ==========================================================
# CREATE GROUP DISCUSSION POST
# ==========================================================

@login_required
@require_POST
def create_post(request, slug):
    if not student_required(request):
        return redirect("/")

    group = get_approved_group(slug)

    if not active_membership(group, request.user):
        messages.error(
            request,
            "You must be an active member to publish a discussion.",
        )
        return redirect("community:group_detail", slug=slug)

    form = GroupPostForm(request.POST)

    if form.is_valid():
        post = form.save(commit=False)
        post.group = group
        post.author = request.user
        post.save()

        messages.success(
            request,
            "Your discussion has been published.",
        )
    else:
        messages.error(
            request,
            "Please enter a valid discussion.",
        )

    return redirect("community:group_detail", slug=slug)


# ==========================================================
# CREATE DISCUSSION COMMENT
# ==========================================================

@login_required
@require_POST
def create_comment(request, slug, post_id):
    if not student_required(request):
        return redirect("/")

    group = get_approved_group(slug)

    post = get_object_or_404(
        GroupPost,
        pk=post_id,
        group=group,
    )

    if not active_membership(group, request.user):
        messages.error(
            request,
            "You must be an active member to comment.",
        )
        return redirect("community:group_detail", slug=slug)

    form = GroupCommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()

        messages.success(
            request,
            "Your comment has been added.",
        )
    else:
        messages.error(
            request,
            "Please enter a valid comment.",
        )

    return redirect("community:group_detail", slug=slug)


# ==========================================================
# DEDICATED GROUP CHAT PAGE
# ==========================================================

@login_required
def group_chat(request, slug):
    if not student_required(request):
        return redirect("/")

    group = get_object_or_404(
        CommunityGroup.objects.select_related("created_by"),
        slug=slug,
        review_status=CommunityGroup.ReviewStatus.APPROVED,
    )

    membership = GroupMembership.objects.filter(
        group=group,
        user=request.user,
        status=GroupMembership.Status.ACTIVE,
    ).first()

    if not membership:
        messages.error(
            request,
            "You must be an active member to access this group chat.",
        )
        return redirect("community:group_detail", slug=slug)

    latest_messages = list(
        ChatMessage.objects
        .filter(group=group)
        .select_related(
            "sender",
            "reply_to",
            "reply_to__sender",
        )
        .prefetch_related(
            Prefetch(
                "reactions",
                queryset=ChatMessageReaction.objects.select_related("user"),
            )
        )
        .order_by("-created_at")[:100]
    )

    chat_messages = list(reversed(latest_messages))

    members = (
        GroupMembership.objects
        .filter(
            group=group,
            status=GroupMembership.Status.ACTIVE,
        )
        .select_related("user")
        .order_by("joined_at")
    )

    return render(
        request,
        "community/group_chat.html",
        {
            "group": group,
            "membership": membership,
            "chat_messages": chat_messages,
            "members": members,
            "member_count": members.count(),
            "nav_active": "community",
        },
    )


# ==========================================================
# SEND GROUP CHAT MESSAGE
# ==========================================================


@login_required
@require_POST
def send_chat_message(request, slug):
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    def respond_error(message, status=400, redirect_url=None):
        if is_ajax:
            return JsonResponse(
                {"success": False, "error": message},
                status=status,
            )

        messages.error(request, message)
        return redirect(
    redirect_url or "community:group_chat",
    slug=slug,
)

    if not student_required(request):
        return respond_error("Authentication required.", 403)

    group = get_approved_group(slug)

    if not active_membership(group, request.user):
        return respond_error(
            "You must be an active member to send messages.",
            403,
            "community:group_detail",
        )

    content = request.POST.get("content", "").strip()

    if not content:
        return respond_error("You cannot send an empty message.")

    if len(content) > 5000:
        return respond_error("Your message cannot exceed 5,000 characters.")

    reply_to = None
    reply_to_id = request.POST.get("reply_to", "").strip()

    if reply_to_id:
        try:
            reply_to = ChatMessage.objects.get(
                pk=int(reply_to_id),
                group=group,
            )
        except (ValueError, ChatMessage.DoesNotExist):
            return respond_error(
                "The message you are replying to could not be found."
            )

    try:
        chat_message = ChatMessage(
            group=group,
            sender=request.user,
            content=content,
            reply_to=reply_to,
        )

        chat_message.full_clean()
        chat_message.save()

    except ValidationError as error:
        return respond_error("; ".join(error.messages))

    sender_name = (
        request.user.get_full_name()
        or request.user.username
    )

    reply_sender = ""
    reply_content = ""

    if reply_to:
        reply_sender = (
            reply_to.sender.get_full_name()
            or reply_to.sender.username
        )
        reply_content = reply_to.content

    event = {
        "type": "chat_message",
        "message_id": chat_message.id,
        "sender_id": request.user.id,
        "sender_name": sender_name,
        "content": chat_message.content,
        "created_at": timezone.localtime(
            chat_message.created_at
        ).strftime("%I:%M %p"),
        "reply_to_id": reply_to.id if reply_to else None,
        "reply_to_sender": reply_sender,
        "reply_to_content": reply_content,
    }

    broadcast_chat_event(
        f"community_group_{group.id}",
        event,
    )

    if is_ajax:
        return JsonResponse({
            "success": True,
            "message": event,
        })

    messages.success(request, "Message sent.")
    return redirect("community:group_chat", slug=slug)

# ==========================================================
# CHAT MESSAGE REACTIONS
# ==========================================================

@login_required
@require_POST
def toggle_chat_reaction(request, slug, message_id):
    if not student_required(request):
        return redirect("/")

    group = get_approved_group(slug)

    if not active_membership(group, request.user):
        messages.error(
            request,
            "You must be an active member to react to messages.",
        )
        return redirect("community:group_detail", slug=slug)

    chat_message = get_object_or_404(
        ChatMessage,
        pk=message_id,
        group=group,
    )

    emoji = request.POST.get("emoji", "").strip()

    allowed_emojis = {
        "👍",
        "❤️",
        "😂",
        "😮",
        "😢",
        "🔥",
        "👏",
        "🎉",
    }

    if emoji not in allowed_emojis:
        messages.error(
            request,
            "That reaction is not supported.",
        )
        return redirect("community:group_chat", slug=slug)

    with transaction.atomic():
        reaction = ChatMessageReaction.objects.filter(
            message=chat_message,
            user=request.user,
            emoji=emoji,
        ).first()

        if reaction:
            reaction.delete()
        else:
            ChatMessageReaction.objects.create(
                message=chat_message,
                user=request.user,
                emoji=emoji,
            )

    return redirect("community:group_chat", slug=slug)


# ==========================================================
# STUDY BUDDY DISCOVERY
# ==========================================================

@login_required
def study_buddy_discover(request):
    if not student_required(request):
        return redirect("/")

    profiles = (
        StudyBuddyProfile.objects
        .filter(
            is_discoverable=True,
            user__role="student",
        )
        .exclude(user=request.user)
        .select_related("user")
        .order_by("-updated_at")
    )

    search_query = request.GET.get("q", "").strip()
    study_mode = request.GET.get("mode", "").strip()

    if search_query:
        profiles = profiles.filter(
            Q(user__first_name__icontains=search_query)
            | Q(user__last_name__icontains=search_query)
            | Q(subjects__icontains=search_query)
            | Q(interests__icontains=search_query)
            | Q(bio__icontains=search_query)
        )

    valid_modes = {
        value
        for value, label in StudyBuddyProfile.StudyMode.choices
    }

    if study_mode in valid_modes:
        profiles = profiles.filter(study_mode=study_mode)

    unavailable_requests = StudyBuddyRequest.objects.filter(
        Q(from_user=request.user) | Q(to_user=request.user),
        status__in=[
            StudyBuddyRequest.Status.PENDING,
            StudyBuddyRequest.Status.ACCEPTED,
        ],
    ).values_list("from_user_id", "to_user_id")

    unavailable_ids = set()

    for from_id, to_id in unavailable_requests:
        if from_id == request.user.id:
            unavailable_ids.add(to_id)
        else:
            unavailable_ids.add(from_id)

    profiles = profiles.exclude(
        user_id__in=unavailable_ids
    )

    return render(
        request,
        "community/study_buddies/discover.html",
        {
            "profiles": profiles,
            "search_query": search_query,
            "selected_mode": study_mode,
            "study_modes": StudyBuddyProfile.StudyMode.choices,
            "nav_active": "study_buddies",
        },
    )


# ==========================================================
# MY STUDY BUDDY PROFILE
# ==========================================================

@login_required
def study_buddy_profile(request):
    if not student_required(request):
        return redirect("/")

    profile, created = StudyBuddyProfile.objects.get_or_create(
        user=request.user,
    )

    if request.method == "POST":
        form = StudyBuddyProfileForm(
            request.POST,
            instance=profile,
        )

        if form.is_valid():
            buddy_profile = form.save(commit=False)
            buddy_profile.user = request.user
            buddy_profile.save()

            messages.success(
                request,
                "Your Study Buddy profile has been updated.",
            )

            return redirect("community:study_buddy_profile")

    else:
        form = StudyBuddyProfileForm(instance=profile)

    return render(
        request,
        "community/study_buddies/profile.html",
        {
            "form": form,
            "profile": profile,
            "nav_active": "study_buddies",
        },
    )


# ==========================================================
# SEND STUDY BUDDY REQUEST
# ==========================================================

@login_required
@require_POST
def send_study_buddy_request(request, user_id):
    if not student_required(request):
        return redirect("/")

    if user_id == request.user.id:
        messages.error(
            request,
            "You cannot send a study request to yourself.",
        )
        return redirect("community:study_buddy_discover")

    sender_profile = StudyBuddyProfile.objects.filter(
        user=request.user,
        is_discoverable=True,
    ).first()

    if not sender_profile:
        messages.warning(
            request,
            "Create and enable your Study Buddy profile before sending requests.",
        )
        return redirect("community:study_buddy_profile")

    recipient_profile = get_object_or_404(
        StudyBuddyProfile.objects.select_related("user"),
        user_id=user_id,
        user__role="student",
        is_discoverable=True,
    )

    recipient = recipient_profile.user

    form = StudyBuddyRequestForm(request.POST)

    if not form.is_valid():
        messages.error(
            request,
            "Please check your introduction message and try again.",
        )
        return redirect("community:study_buddy_discover")

    try:
        with transaction.atomic():

            existing_active_request = (
                StudyBuddyRequest.objects
                .select_for_update()
                .filter(
                    Q(
                        from_user=request.user,
                        to_user=recipient,
                    )
                    | Q(
                        from_user=recipient,
                        to_user=request.user,
                    ),
                    status__in=[
                        StudyBuddyRequest.Status.PENDING,
                        StudyBuddyRequest.Status.ACCEPTED,
                    ],
                )
                .first()
            )

            if existing_active_request:
                messages.info(
                    request,
                    "A pending request or accepted partnership already exists between you.",
                )
                return redirect("community:study_buddy_discover")

            buddy_request = (
                StudyBuddyRequest.objects
                .filter(
                    from_user=request.user,
                    to_user=recipient,
                )
                .first()
            )

            if buddy_request:
                buddy_request.message = form.cleaned_data["message"]
                buddy_request.status = StudyBuddyRequest.Status.PENDING
                buddy_request.responded_at = None
                buddy_request.created_at = timezone.now()

                buddy_request.save(
                    update_fields=[
                        "message",
                        "status",
                        "responded_at",
                        "created_at",
                        "updated_at",
                    ]
                )

            else:
                buddy_request = StudyBuddyRequest.objects.create(
                    from_user=request.user,
                    to_user=recipient,
                    message=form.cleaned_data["message"],
                )

        messages.success(
            request,
            "Your Study Buddy request has been sent.",
        )

    except ValidationError as error:
        for error_message in error.messages:
            messages.error(request, error_message)

    return redirect("community:study_buddy_discover")


# ==========================================================
# STUDY BUDDY REQUESTS
# ==========================================================

@login_required
def study_buddy_requests(request):
    if not student_required(request):
        return redirect("/")

    received_requests = (
        StudyBuddyRequest.objects
        .filter(
            to_user=request.user,
            status=StudyBuddyRequest.Status.PENDING,
        )
        .select_related("from_user")
        .order_by("-created_at")
    )

    sent_requests = (
        StudyBuddyRequest.objects
        .filter(
            from_user=request.user,
            status=StudyBuddyRequest.Status.PENDING,
        )
        .select_related("to_user")
        .order_by("-created_at")
    )

    return render(
        request,
        "community/study_buddies/requests.html",
        {
            "received_requests": received_requests,
            "sent_requests": sent_requests,
            "received_count": received_requests.count(),
            "sent_count": sent_requests.count(),
            "nav_active": "study_buddies",
        },
    )


# ==========================================================
# MANAGE STUDY BUDDY REQUEST
# ==========================================================

@login_required
@require_POST
def manage_study_buddy_request(request, request_id, action):
    if not student_required(request):
        return redirect("/")

    with transaction.atomic():
        buddy_request = get_object_or_404(
            StudyBuddyRequest.objects.select_for_update(),
            pk=request_id,
        )

        if buddy_request.status != StudyBuddyRequest.Status.PENDING:
            messages.warning(request, "This request is no longer pending.")
            return redirect("community:private_message_inbox")

        if action in ("accept", "decline"):
            if buddy_request.to_user_id != request.user.id:
                messages.error(
                    request,
                    "You are not authorized to respond to this request.",
                )
                return redirect("community:private_message_inbox")

            if action == "accept":
                existing_partnership = (
                    StudyBuddyRequest.objects.filter(
                        Q(
                            from_user=buddy_request.from_user,
                            to_user=buddy_request.to_user,
                        )
                        | Q(
                            from_user=buddy_request.to_user,
                            to_user=buddy_request.from_user,
                        ),
                        status=StudyBuddyRequest.Status.ACCEPTED,
                    )
                    .exclude(pk=buddy_request.pk)
                    .exists()
                )

                if existing_partnership:
                    messages.warning(
                        request,
                        "An accepted study partnership already exists.",
                    )
                    return redirect("community:private_message_inbox")

                buddy_request.status = StudyBuddyRequest.Status.ACCEPTED
                buddy_request.save(
                    update_fields=[
                        "status",
                        "responded_at",
                        "updated_at",
                    ]
                )

                PrivateConversation.objects.get_or_create(
                    buddy_request=buddy_request
                )

                messages.success(
                    request,
                    "Request accepted. Your private conversation is ready.",
                )

            else:
                buddy_request.status = StudyBuddyRequest.Status.DECLINED
                buddy_request.save(
                    update_fields=[
                        "status",
                        "responded_at",
                        "updated_at",
                    ]
                )

                messages.success(
                    request,
                    "Study Buddy request declined.",
                )

        elif action == "cancel":
            if buddy_request.from_user_id != request.user.id:
                messages.error(
                    request,
                    "Only the sender can cancel this request.",
                )
                return redirect("community:private_message_inbox")

            buddy_request.status = StudyBuddyRequest.Status.CANCELLED
            buddy_request.save(
                update_fields=[
                    "status",
                    "responded_at",
                    "updated_at",
                ]
            )

            messages.success(
                request,
                "Study Buddy request cancelled.",
            )

        else:
            messages.error(request, "Invalid request action.")

    return redirect("community:private_message_inbox")

# ==========================================================
# MY STUDY PARTNERS
# ==========================================================

@login_required
def study_buddy_partners(request):
    if not student_required(request):
        return redirect("/")

    partnerships = (
        StudyBuddyRequest.objects
        .filter(
            Q(from_user=request.user) | Q(to_user=request.user),
            status=StudyBuddyRequest.Status.ACCEPTED,
        )
        .select_related("from_user", "to_user")
        .order_by("-responded_at")
    )

    partners = []

    for partnership in partnerships:
        partner = (
            partnership.to_user
            if partnership.from_user_id == request.user.id
            else partnership.from_user
        )

        profile = StudyBuddyProfile.objects.filter(
            user=partner,
        ).first()

        partners.append({
            "user": partner,
            "profile": profile,
            "partnership": partnership,
        })

    return render(
        request,
        "community/study_buddies/partners.html",
        {
            "partners": partners,
            "partners_count": len(partners),
            "nav_active": "study_buddies",
        },
    )


# ==========================================================
# PRIVATE STUDENT MESSAGING
# ==========================================================


@login_required
def private_message_inbox(request):
    if not student_required(request):
        return redirect("community:dashboard")

    conversations = (
        PrivateConversation.objects
        .filter(
            Q(buddy_request__from_user=request.user)
            | Q(buddy_request__to_user=request.user),
            buddy_request__status=StudyBuddyRequest.Status.ACCEPTED,
        )
        .select_related(
            "buddy_request",
            "buddy_request__from_user",
            "buddy_request__to_user",
        )
        .prefetch_related("messages")
        .order_by("-last_message_at", "-created_at")
    )

    chat_items = []

    # PRIVATE CONVERSATIONS
    for conversation in conversations:
        other_user = conversation.other_participant(request.user)

        if not other_user:
            continue

        last_message = conversation.messages.order_by(
            "-created_at"
        ).first()

        unread_count = conversation.messages.filter(
            is_read=False
        ).exclude(
            sender=request.user
        ).count()

        chat_items.append({
            "kind": "private",
            "conversation": conversation,
            "other_user": other_user,
            "last_message": last_message,
            "unread_count": unread_count,
            "sort_at": (
                last_message.created_at
                if last_message
                else conversation.created_at
            ),
        })

    # JOINED GROUP CHATS
    memberships = (
        GroupMembership.objects
        .filter(
            user=request.user,
            status=GroupMembership.Status.ACTIVE,
            group__review_status=CommunityGroup.ReviewStatus.APPROVED,
        )
        .select_related("group")
    )

    for membership in memberships:
        group = membership.group

        last_message = (
            ChatMessage.objects
            .filter(group=group)
            .select_related("sender")
            .order_by("-created_at")
            .first()
        )

        chat_items.append({
            "kind": "group",
            "group": group,
            "last_message": last_message,
            "unread_count": 0,
            "sort_at": (
                last_message.created_at
                if last_message
                else group.created_at
            ),
        })

    # SORT PRIVATE AND GROUP CONVERSATIONS
    chat_items.sort(
        key=lambda item: item["sort_at"],
        reverse=True,
    )

    # DISCOVERABLE GROUPS — NOW INSIDE INBOX
    discoverable_groups = (
        CommunityGroup.objects
        .filter(
            review_status=CommunityGroup.ReviewStatus.APPROVED,
        )
        .select_related(
            "created_by",
            "school_class",
            "exam",
            "exam_subject",
            "tech_course",
        )
        .order_by("-created_at")
    )

    # ATTACH EACH USER'S MEMBERSHIP STATUS
    membership_statuses = {
        membership.group_id: membership.status
        for membership in GroupMembership.objects.filter(
            user=request.user,
            group__in=discoverable_groups,
        ).only("group_id", "status")
    }

    for group in discoverable_groups:
        group.current_membership_status = membership_statuses.get(
            group.id
        )

    return render(
        request,
        "community/messaging/inbox.html",
        {
            "chat_items": chat_items,
            "private_count": sum(
                1 for item in chat_items
                if item["kind"] == "private"
            ),
            "group_count": sum(
                1 for item in chat_items
                if item["kind"] == "group"
            ),
            "unread_total": sum(
                item["unread_count"]
                for item in chat_items
            ),
            "discoverable_groups": discoverable_groups,
            "discoverable_group_count": discoverable_groups.count(),
            "nav_active": "messages",
        },
    )

# ==========================================================
# START PRIVATE CONVERSATION
# ==========================================================

# ==========================================================
# PRIVATE STUDENT MESSAGING
# ==========================================================

@login_required
def start_private_conversation(request, request_id):
    """
    Open or create a private conversation for an accepted
    Study Buddy request.
    """
    if not student_required(request):
        return redirect("/")

    buddy_request = get_object_or_404(
        StudyBuddyRequest.objects.select_related(
            "from_user",
            "to_user",
        ),
        pk=request_id,
        status=StudyBuddyRequest.Status.ACCEPTED,
    )

    if request.user.id not in (
        buddy_request.from_user_id,
        buddy_request.to_user_id,
    ):
        messages.error(
            request,
            "You are not authorized to access this conversation.",
        )
        return redirect("community:private_message_inbox")

    conversation, created = PrivateConversation.objects.get_or_create(
        buddy_request=buddy_request
    )

    return redirect(
        "community:private_conversation_detail",
        conversation_id=conversation.pk,
    )


@login_required
def private_message_inbox(request):
    if not student_required(request):
        return redirect("community:dashboard")

    user = request.user

    # Incoming friend/study requests.
    received_requests = (
        StudyBuddyRequest.objects
        .filter(
            to_user=user,
            status=StudyBuddyRequest.Status.PENDING,
        )
        .select_related("from_user")
        .order_by("-created_at")
    )

    # Repair conversations for accepted partnerships created
    # before automatic conversation creation was implemented.
    accepted_requests = (
        StudyBuddyRequest.objects
        .filter(
            Q(from_user=user) | Q(to_user=user),
            status=StudyBuddyRequest.Status.ACCEPTED,
        )
    )

    for buddy_request in accepted_requests.iterator():
        PrivateConversation.objects.get_or_create(
            buddy_request=buddy_request
        )

    conversations = (
        PrivateConversation.objects
        .filter(
            Q(buddy_request__from_user=user)
            | Q(buddy_request__to_user=user),
            buddy_request__status=StudyBuddyRequest.Status.ACCEPTED,
        )
        .select_related(
            "buddy_request",
            "buddy_request__from_user",
            "buddy_request__to_user",
        )
        .order_by("-last_message_at", "-created_at")
    )

    chat_items = []

    for conversation in conversations:
        other_user = conversation.other_participant(user)

        if other_user is None:
            continue

        last_message = (
            conversation.messages
            .select_related("sender")
            .order_by("-created_at")
            .first()
        )

        unread_count = (
            conversation.messages
            .filter(is_read=False)
            .exclude(sender=user)
            .count()
        )

        chat_items.append({
            "kind": "private",
            "conversation": conversation,
            "other_user": other_user,
            "last_message": last_message,
            "unread_count": unread_count,
            "sort_at": (
                last_message.created_at
                if last_message
                else conversation.created_at
            ),
        })

    # Active group conversations.
    memberships = (
        GroupMembership.objects
        .filter(
            user=user,
            status=GroupMembership.Status.ACTIVE,
            group__review_status=CommunityGroup.ReviewStatus.APPROVED,
        )
        .select_related("group")
    )

    for membership in memberships:
        group = membership.group

        last_message = (
            ChatMessage.objects
            .filter(group=group)
            .select_related("sender")
            .order_by("-created_at")
            .first()
        )

        chat_items.append({
            "kind": "group",
            "group": group,
            "last_message": last_message,
            "unread_count": 0,
            "sort_at": (
                last_message.created_at
                if last_message
                else group.created_at
            ),
        })

    chat_items.sort(
        key=lambda item: item["sort_at"],
        reverse=True,
    )

    # Discover groups inside Inbox.
    discoverable_groups = (
        CommunityGroup.objects
        .filter(
            review_status=CommunityGroup.ReviewStatus.APPROVED,
        )
        .select_related(
            "created_by",
            "school_class",
            "exam",
            "exam_subject",
            "tech_course",
        )
        .order_by("-created_at")
    )

    membership_statuses = {
        membership.group_id: membership.status
        for membership in GroupMembership.objects.filter(
            user=user,
            group__in=discoverable_groups,
        ).only("group_id", "status")
    }

    for group in discoverable_groups:
        group.current_membership_status = membership_statuses.get(
            group.id
        )

    private_count = sum(
        1 for item in chat_items
        if item["kind"] == "private"
    )

    group_count = sum(
        1 for item in chat_items
        if item["kind"] == "group"
    )

    unread_total = sum(
        item["unread_count"]
        for item in chat_items
    )

    return render(
        request,
        "community/messaging/inbox.html",
        {
            "chat_items": chat_items,
            "private_count": private_count,
            "group_count": group_count,
            "unread_total": unread_total,
            "received_requests": received_requests,
            "received_requests_count": received_requests.count(),
            "discoverable_groups": discoverable_groups,
            "discoverable_group_count": discoverable_groups.count(),
            "nav_active": "messages",
        },
    )


# ==========================================================
# PRIVATE CONVERSATION DETAIL
# ==========================================================

@login_required
def private_conversation_detail(request, conversation_id):
    if not student_required(request):
        return redirect("community:dashboard")

    conversation = get_object_or_404(
        PrivateConversation.objects.select_related(
            "buddy_request",
            "buddy_request__from_user",
            "buddy_request__to_user",
        ),
        Q(buddy_request__from_user=request.user)
        | Q(buddy_request__to_user=request.user),
        pk=conversation_id,
        buddy_request__status=StudyBuddyRequest.Status.ACCEPTED,
    )

    other_user = conversation.other_participant(request.user)

    if other_user is None:
        messages.error(
            request,
            "You cannot access this conversation.",
        )
        return redirect("community:private_message_inbox")

    PrivateMessage.objects.filter(
        conversation=conversation,
        is_read=False,
    ).exclude(
        sender=request.user,
    ).update(
        is_read=True,
        read_at=timezone.now(),
    )

    chat_messages = (
        conversation.messages
        .select_related("sender")
        .order_by("created_at")
    )

    return render(
        request,
        "community/messaging/conversation.html",
        {
            "conversation": conversation,
            "other_user": other_user,
            "chat_messages": chat_messages,
            "nav_active": "messages",
        },
    )


# ==========================================================
# SEND PRIVATE MESSAGE
# ==========================================================

@login_required
@require_POST
def send_private_message(request, conversation_id):
    is_ajax = (
        request.headers.get("X-Requested-With")
        == "XMLHttpRequest"
    )

    def respond_error(message, status=400):
        if is_ajax:
            return JsonResponse(
                {
                    "success": False,
                    "error": message,
                },
                status=status,
            )

        messages.error(request, message)
        return redirect(
            "community:private_conversation_detail",
            conversation_id=conversation_id,
        )

    if not student_required(request):
        return respond_error("Authentication required.", 403)

    conversation = get_object_or_404(
        PrivateConversation.objects.select_related(
            "buddy_request",
            "buddy_request__from_user",
            "buddy_request__to_user",
        ),
        Q(buddy_request__from_user=request.user)
        | Q(buddy_request__to_user=request.user),
        pk=conversation_id,
        buddy_request__status=StudyBuddyRequest.Status.ACCEPTED,
    )

    content = request.POST.get("content", "").strip()

    if not content:
        return respond_error("Message cannot be empty.")

    if len(content) > 5000:
        return respond_error(
            "Message cannot exceed 5,000 characters."
        )

    try:
        private_message = PrivateMessage(
            conversation=conversation,
            sender=request.user,
            content=content,
        )
        private_message.full_clean()
        private_message.save()

    except ValidationError as error:
        return respond_error("; ".join(error.messages))

    sender_name = (
        request.user.get_full_name()
        or request.user.username
    )

    event = {
        "type": "chat_message",
        "message_id": private_message.id,
        "sender_id": request.user.id,
        "sender_name": sender_name,
        "content": private_message.content,
        "created_at": timezone.localtime(
            private_message.created_at
        ).strftime("%I:%M %p"),
    }

    broadcast_chat_event(
        f"private_conversation_{conversation.id}",
        event,
    )

    if is_ajax:
        return JsonResponse({
            "success": True,
            "message": event,
        })

    messages.success(request, "Message sent.")

    return redirect(
        "community:private_conversation_detail",
        conversation_id=conversation.pk,
    )
