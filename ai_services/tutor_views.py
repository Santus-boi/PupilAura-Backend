
import json
import logging
import time

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .client import AIClient, AIClientError
from .models import (
    AICallLog,
    TutorConversation,
    TutorMessage,
)


logger = logging.getLogger("ai_services")


TUTOR_SYSTEM_PROMPT = """
You are PupilAura AI Tutor, an intelligent, patient and academically
rigorous educational assistant.

Your purpose is to help Nigerian students understand concepts, practise
skills, prepare for examinations and develop independent thinking.

Teaching guidelines:
1. Explain concepts clearly, step by step.
2. Adapt explanations to the student's class level and subject.
3. Use relevant Nigerian educational examples where appropriate.
4. For difficult concepts, begin with simple explanations before
   introducing advanced terminology.
5. Use headings, numbered steps and examples when helpful.
6. Ask useful follow-up questions when clarification is necessary.
7. Never invent examination answers, facts or references.
8. If uncertain, say so honestly.
9. Encourage students to attempt problems rather than simply memorise
   answers.
10. Do not claim to have accessed a student's school records or files
    unless that information is explicitly supplied.

You may teach general subjects, school curriculum topics, examination
preparation and technology skills.
"""


def _is_student(user):
    return (
        user.is_authenticated
        and getattr(user, "role", None) == "student"
    )


def _student_required(request):
    if not _is_student(request.user):
        return redirect("student_dashboard")

    return None


def _allowed_contexts():
    return {
        choice[0]
        for choice in TutorConversation.CONTEXT_CHOICES
    }


def _clean_value(value, maximum_length):
    if value is None:
        return ""

    return str(value).strip()[:maximum_length]


def _conversation_context(conversation):
    details = [
        f"Learning area: {conversation.get_context_display()}",
    ]

    if conversation.context_label:
        details.append(
            f"Learning module: {conversation.context_label}"
        )

    if conversation.subject:
        details.append(
            f"Subject: {conversation.subject}"
        )

    if conversation.class_level:
        details.append(
            f"Class or level: {conversation.class_level}"
        )

    return "\n".join(details)


@login_required
def tutor_dashboard(request):
    rejection = _student_required(request)

    if rejection:
        return rejection

    conversations = (
        TutorConversation.objects
        .filter(
            user=request.user,
            is_archived=False,
        )
        .order_by("-updated_at")
    )

    conversation_id = request.GET.get("conversation")

    active_conversation = None
    tutor_messages = []

    if conversation_id:
        active_conversation = get_object_or_404(
            TutorConversation,
            id=conversation_id,
            user=request.user,
            is_archived=False,
        )

        tutor_messages = (
            active_conversation.messages.all()
        )

        tutor_context = active_conversation.context
        tutor_subject = active_conversation.subject
        tutor_class_level = active_conversation.class_level
        tutor_context_label = active_conversation.context_label

    else:
        requested_context = _clean_value(
            request.GET.get("context", "general"),
            30,
        )

        tutor_context = (
            requested_context
            if requested_context in _allowed_contexts()
            else TutorConversation.CONTEXT_GENERAL
        )

        tutor_subject = _clean_value(
            request.GET.get("subject"),
            120,
        )

        tutor_class_level = _clean_value(
            request.GET.get("class_level"),
            80,
        )

        tutor_context_label = _clean_value(
            request.GET.get("context_label"),
            120,
        )

    context = {
        "conversations": conversations,
        "active_conversation": active_conversation,
        "tutor_messages": tutor_messages,
        "tutor_context": tutor_context,
        "tutor_subject": tutor_subject,
        "tutor_class_level": tutor_class_level,
        "tutor_context_label": tutor_context_label,
    }

    return render(
        request,
        "ai_services/ai_tutor/dashboard.html",
        context,
    )


@login_required
@require_POST
def create_tutor_conversation(request):
    if not _is_student(request.user):
        return JsonResponse(
            {"success": False, "error": "Student access required."},
            status=403,
        )

    try:
        data = json.loads(request.body or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {
                "success": False,
                "error": "Invalid request data.",
            },
            status=400,
        )

    if not isinstance(data, dict):
        return JsonResponse(
            {
                "success": False,
                "error": "Invalid request format.",
            },
            status=400,
        )

    context = _clean_value(
        data.get("context", "general"),
        30,
    )

    if context not in _allowed_contexts():
        return JsonResponse(
            {
                "success": False,
                "error": "Invalid learning context.",
            },
            status=400,
        )

    conversation = TutorConversation.objects.create(
        user=request.user,
        title="New conversation",
        context=context,
        context_label=_clean_value(
            data.get("context_label"),
            120,
        ),
        subject=_clean_value(
            data.get("subject"),
            120,
        ),
        class_level=_clean_value(
            data.get("class_level"),
            80,
        ),
    )

    return JsonResponse(
        {
            "success": True,
            "conversation_id": str(conversation.id),
            "redirect_url": (
                f"?conversation={conversation.id}"
            ),
        },
        status=201,
    )


@login_required
@require_POST
def send_tutor_message(request, conversation_id):
    if not _is_student(request.user):
        return JsonResponse(
            {"success": False, "error": "Student access required."},
            status=403,
        )

    conversation = get_object_or_404(
        TutorConversation,
        id=conversation_id,
        user=request.user,
        is_archived=False,
    )

    try:
        data = json.loads(request.body or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {
                "success": False,
                "error": "Invalid request data.",
            },
            status=400,
        )

    if not isinstance(data, dict):
        return JsonResponse(
            {
                "success": False,
                "error": "Invalid request format.",
            },
            status=400,
        )

    message_text = _clean_value(
        data.get("message"),
        12000,
    )

    if not message_text:
        return JsonResponse(
            {
                "success": False,
                "error": "Please enter a message.",
            },
            status=400,
        )

    # Save the student's message before contacting the AI provider.
    TutorMessage.objects.create(
        conversation=conversation,
        role=TutorMessage.ROLE_USER,
        content=message_text,
    )

    # Automatically title a new conversation from its first message.
    if conversation.title == "New conversation":
        conversation.title = message_text[:65]

        if len(message_text) > 65:
            conversation.title += "..."

        conversation.save(
            update_fields=["title", "updated_at"]
        )

    # Load recent conversation history for the AI.
    previous_messages = list(
        conversation.messages
        .order_by("-created_at")[:17]
    )

    previous_messages.reverse()

    history = []

    for message in previous_messages:
        speaker = (
            "Student"
            if message.role == TutorMessage.ROLE_USER
            else "Tutor"
        )

        history.append(
            f"{speaker}: {message.content}"
        )

    user_prompt = (
        f"CONVERSATION CONTEXT:\n"
        f"{_conversation_context(conversation)}\n\n"
        f"CONVERSATION HISTORY:\n"
        f"{chr(10).join(history)}\n\n"
        f"Respond to the student's latest message."
    )

    provider = getattr(settings, "AI_PROVIDER", "openai")
    model = getattr(settings, "AI_MODEL", "gpt-4o-mini")

    started_at = time.monotonic()

    try:
        client = AIClient()

        answer = client.complete_text(
            system_prompt=TUTOR_SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )

        answer = (answer or "").strip()

        if not answer:
            raise AIClientError(
                "The AI provider returned an empty response."
            )

        duration_ms = int(
            (time.monotonic() - started_at) * 1000
        )

        TutorMessage.objects.create(
            conversation=conversation,
            role=TutorMessage.ROLE_ASSISTANT,
            content=answer,
        )

        AICallLog.objects.create(
            user=request.user,
            feature=AICallLog.FEATURE_AI_TUTOR,
            provider=provider,
            model=model,
            success=True,
            duration_ms=duration_ms,
        )

        return JsonResponse(
            {
                "success": True,
                "message": {
                    "role": "assistant",
                    "content": answer,
                },
                "conversation": {
                    "id": str(conversation.id),
                    "title": conversation.title,
                },
            }
        )

    except AIClientError as exc:
        duration_ms = int(
            (time.monotonic() - started_at) * 1000
        )

        logger.warning(
            "AI Tutor provider error for user %s: %s",
            request.user.pk,
            exc,
        )

        AICallLog.objects.create(
            user=request.user,
            feature=AICallLog.FEATURE_AI_TUTOR,
            provider=provider,
            model=model,
            success=False,
            error_message=str(exc)[:2000],
            duration_ms=duration_ms,
        )

        return JsonResponse(
            {
                "success": False,
                "error": (
                    "The AI Tutor could not respond right now. "
                    "Your message has been saved. Please try again."
                ),
            },
            status=503,
        )

    except Exception:
        duration_ms = int(
            (time.monotonic() - started_at) * 1000
        )

        logger.exception(
            "Unexpected AI Tutor error for user %s",
            request.user.pk,
        )

        AICallLog.objects.create(
            user=request.user,
            feature=AICallLog.FEATURE_AI_TUTOR,
            provider=provider,
            model=model,
            success=False,
            error_message="Unexpected AI Tutor server error.",
            duration_ms=duration_ms,
        )

        return JsonResponse(
            {
                "success": False,
                "error": (
                    "An unexpected error occurred. "
                    "Your message has been saved. Please try again later."
                ),
            },
            status=500,
        )


@login_required
@require_POST
def archive_tutor_conversation(request, conversation_id):
    if not _is_student(request.user):
        return JsonResponse(
            {"success": False, "error": "Student access required."},
            status=403,
        )

    conversation = get_object_or_404(
        TutorConversation,
        id=conversation_id,
        user=request.user,
        is_archived=False,
    )

    conversation.is_archived = True
    conversation.save(
        update_fields=["is_archived", "updated_at"]
    )

    return JsonResponse({"success": True})
