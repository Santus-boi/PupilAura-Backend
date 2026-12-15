import requests
import logging
import time
from io import BytesIO

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from exam_prep.models import ExamSyllabus, SyllabusTopic
from ai_services.client import AIClient, AIClientError
from ai_services.logging import record_ai_call

from .admin_access import admin_required
from .syllabus_extraction_views import get_cloudinary_pdf_bytes


logger = logging.getLogger(__name__)

MAX_EXTRACTED_CHARACTERS = 200000
MAX_AI_SOURCE_CHARACTERS = 60000
MAX_PAGES = 500
MAX_TOPICS = 80


SYLLABUS_SYSTEM_PROMPT = """
You are an expert Nigerian examination curriculum analyst.

Your task is to identify the topics and learning objectives explicitly
supported by the supplied examination syllabus.

STRICT RULES:
1. Use only information supported by the supplied syllabus.
2. Never invent topics, subtopics, examination requirements or objectives.
3. Preserve the meaning and terminology used by the syllabus.
4. Combine repeated references to the same topic where appropriate.
5. Do not turn general advice or recommended textbooks into topics.
6. Keep topics in the order in which they appear in the syllabus.
7. If the syllabus does not contain enough information to identify
   a topic reliably, do not include that topic.
8. Learning objectives must describe what the student should learn
   from the source material.
9. Return valid JSON only. Do not include markdown or commentary.

Return this exact JSON structure:

{
  "topics": [
    {
      "title": "Topic title",
      "description": "Brief description supported by the syllabus",
      "learning_objectives": [
        "First learning objective",
        "Second learning objective"
      ]
    }
  ]
}
"""


@admin_required
@require_POST
def process_exam_syllabus(request, syllabus_id):
    """
    Extract an examination syllabus PDF, save its text, and generate
    unpublished SyllabusTopic drafts for admin review.
    """

    syllabus = get_object_or_404(
        ExamSyllabus.objects.select_related(
            "subject",
            "subject__exam",
        ),
        pk=syllabus_id,
    )

    if not syllabus.pdf_file:
        return JsonResponse(
            {
                "success": False,
                "error": "Upload a syllabus PDF before processing.",
            },
            status=400,
        )

    # Never overwrite topics that an administrator may already have edited.
    if syllabus.topics.exists():
        return JsonResponse(
            {
                "success": False,
                "error": (
                    "This syllabus already has topics. "
                    "Existing topics were not changed. "
                    "Review or manage them before attempting another process."
                ),
                "existing_topics": syllabus.topics.count(),
            },
            status=409,
        )

    syllabus.processing_status = "processing"
    syllabus.processing_error = ""
    syllabus.save(
        update_fields=[
            "processing_status",
            "processing_error",
            "updated_at",
        ]
    )

    started_at = time.monotonic()
    client = None

    try:
        # Retrieve the PDF using the existing authenticated Cloudinary helper.
        pdf_bytes = get_cloudinary_pdf_bytes(
            syllabus.pdf_file.name
        )

        reader = PdfReader(
            BytesIO(pdf_bytes),
            strict=False,
        )

        if reader.is_encrypted:
            try:
                decrypted = reader.decrypt("")
            except Exception:
                decrypted = 0

            if not decrypted:
                raise ValueError(
                    "This PDF is password-protected."
                )

        total_pages = len(reader.pages)

        if total_pages == 0:
            raise ValueError("The uploaded PDF contains no pages.")

        if total_pages > MAX_PAGES:
            raise ValueError(
                f"This PDF has {total_pages} pages. "
                f"The current processing limit is {MAX_PAGES} pages."
            )

        page_parts = []
        extracted_characters = 0

        for page_number, page in enumerate(reader.pages, start=1):
            page_text = (page.extract_text() or "").strip()

            if not page_text:
                continue

            remaining = (
                MAX_EXTRACTED_CHARACTERS - extracted_characters
            )

            if remaining <= 0:
                break

            page_text = page_text[:remaining]

            page_parts.append(
                f"\n--- PAGE {page_number} ---\n{page_text}"
            )

            extracted_characters += len(page_text)

        extracted_text = "\n".join(page_parts).strip()

        if not extracted_text:
            raise ValueError(
                "No selectable text was found in this PDF. "
                "It may be a scanned document requiring OCR."
            )

        # Save the extracted source before making the AI request.
        syllabus.extracted_text = extracted_text
        syllabus.save(
            update_fields=[
                "extracted_text",
                "updated_at",
            ]
        )

        # Do not silently send only part of a syllabus to the AI.
        if len(extracted_text) > MAX_AI_SOURCE_CHARACTERS:
            raise ValueError(
                "The PDF text was extracted and saved, but it exceeds "
                "the current AI processing limit of "
                f"{MAX_AI_SOURCE_CHARACTERS} characters. "
                "The syllabus needs section-by-section processing."
            )

        client = AIClient()

        user_prompt = f"""
EXAMINATION: {syllabus.subject.exam.name}
SUBJECT: {syllabus.subject.name}
SYLLABUS TITLE: {syllabus.title}

SOURCE DOCUMENT TEXT:

{extracted_text}

Identify the examination topics and learning objectives using
the source document only.

Do not add outside curriculum knowledge.
Return the required JSON object.
"""

        payload = client.complete_json(
            system_prompt=SYLLABUS_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            schema={"type": "object"},
        )

        topics = payload.get("topics")

        if not isinstance(topics, list) or not topics:
            raise AIClientError(
                "The AI did not return a usable topic list."
            )

        if len(topics) > MAX_TOPICS:
            raise AIClientError(
                f"The AI returned more than {MAX_TOPICS} topics. "
                "The draft was rejected for safety."
            )

        cleaned_topics = []

        for index, topic in enumerate(topics, start=1):
            if not isinstance(topic, dict):
                raise AIClientError(
                    f"Topic {index} has an invalid format."
                )

            title = str(topic.get("title") or "").strip()
            description = str(
                topic.get("description") or ""
            ).strip()

            objectives = topic.get("learning_objectives")

            if not title:
                raise AIClientError(
                    f"Topic {index} has no title."
                )

            if not isinstance(objectives, list):
                raise AIClientError(
                    f"Topic {index} has invalid learning objectives."
                )

            cleaned_objectives = [
                str(item).strip()
                for item in objectives
                if str(item).strip()
            ]

            if not cleaned_objectives:
                raise AIClientError(
                    f"Topic {index} has no learning objectives."
                )

            cleaned_topics.append(
                {
                    "title": title[:255],
                    "description": description,
                    "learning_objectives": "\n".join(
                        f"- {item}"
                        for item in cleaned_objectives
                    ),
                    "order": index,
                }
            )

        # Create all drafts together. If creation fails, none are saved.
        with transaction.atomic():
            for topic_data in cleaned_topics:
                SyllabusTopic.objects.create(
                    syllabus=syllabus,
                    title=topic_data["title"],
                    description=topic_data["description"],
                    learning_objectives=topic_data[
                        "learning_objectives"
                    ],
                    order=topic_data["order"],
                    published=False,
                )

            syllabus.processing_status = "processed"
            syllabus.processing_error = ""
            syllabus.processed_at = timezone.now()

            syllabus.save(
                update_fields=[
                    "processing_status",
                    "processing_error",
                    "processed_at",
                    "updated_at",
                ]
            )

        duration_ms = int(
            (time.monotonic() - started_at) * 1000
        )

        record_ai_call(
            user=request.user,
            feature="syllabus_processing",
            provider=client.provider,
            model=client.model,
            success=True,
            duration_ms=duration_ms,
        )

        return JsonResponse(
            {
                "success": True,
                "message": (
                    "Syllabus processing completed. "
                    "Generated topics are saved as unpublished drafts."
                ),
                "syllabus": {
                    "id": syllabus.pk,
                    "title": syllabus.title,
                    "subject": syllabus.subject.name,
                    "exam": syllabus.subject.exam.name,
                    "processing_status": syllabus.processing_status,
                    "character_count": len(extracted_text),
                },
                "topics_created": len(cleaned_topics),
                "topics": [
                    {
                        "title": item["title"],
                        "description": item["description"],
                        "learning_objectives": item[
                            "learning_objectives"
                        ],
                        "order": item["order"],
                        "published": False,
                    }
                    for item in cleaned_topics
                ],
            }
        )

    except Exception as exc:
        logger.exception(
            "Syllabus processing failed for syllabus %s",
            syllabus.pk,
        )

        error_message = str(exc)[:2000]

        syllabus.processing_status = "failed"
        syllabus.processing_error = error_message
        syllabus.save(
            update_fields=[
                "processing_status",
                "processing_error",
                "updated_at",
            ]
        )

        if client is not None:
            duration_ms = int(
                (time.monotonic() - started_at) * 1000
            )

            record_ai_call(
                user=request.user,
                feature="syllabus_processing",
                provider=client.provider,
                model=client.model,
                success=False,
                error_message=error_message[:1000],
                duration_ms=duration_ms,
            )

        status_code = 422

        if isinstance(exc, AIClientError):
            status_code = 502

        elif isinstance(exc, requests.RequestException):
            status_code = 502

        elif isinstance(exc, PdfReadError):
            status_code = 422

        return JsonResponse(
            {
                "success": False,
                "error": error_message,
                "processing_status": "failed",
                "extracted_text_saved": bool(
                    syllabus.extracted_text
                ),
            },
            status=status_code,
        )
