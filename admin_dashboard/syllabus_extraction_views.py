
import logging
from io import BytesIO

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from exam_prep.models import ExamSyllabus
from .admin_access import admin_required


logger = logging.getLogger(__name__)

MAX_EXTRACTED_CHARACTERS = 200000
MAX_PAGES = 500


@admin_required
@require_GET
def extract_syllabus_text(request, syllabus_id):
    syllabus = get_object_or_404(
        ExamSyllabus.objects.select_related("subject", "subject__exam"),
        pk=syllabus_id,
    )

    if not syllabus.pdf_file:
        return JsonResponse(
            {
                "success": False,
                "error": "This syllabus does not have an uploaded PDF.",
            },
            status=404,
        )

    try:
        with syllabus.pdf_file.open("rb") as uploaded_file:
            pdf_bytes = uploaded_file.read()

        if not pdf_bytes:
            return JsonResponse(
                {
                    "success": False,
                    "error": "The uploaded PDF is empty.",
                },
                status=422,
            )

        reader = PdfReader(BytesIO(pdf_bytes), strict=False)

        if reader.is_encrypted:
            try:
                decrypt_result = reader.decrypt("")
            except Exception:
                decrypt_result = 0

            if not decrypt_result:
                return JsonResponse(
                    {
                        "success": False,
                        "error": "This PDF is password-protected.",
                    },
                    status=422,
                )

        total_pages = len(reader.pages)
        pages_to_process = min(total_pages, MAX_PAGES)

        extracted_pages = []
        combined_parts = []
        characters_extracted = 0
        truncated = total_pages > MAX_PAGES

        for page_number in range(pages_to_process):
            try:
                page_text = reader.pages[page_number].extract_text() or ""
            except Exception:
                logger.exception(
                    "Text extraction failed on page %s of syllabus %s",
                    page_number + 1,
                    syllabus.pk,
                )
                page_text = ""

            remaining = MAX_EXTRACTED_CHARACTERS - characters_extracted

            if remaining <= 0:
                truncated = True
                break

            if len(page_text) > remaining:
                page_text = page_text[:remaining]
                truncated = True

            page_text = page_text.strip()

            extracted_pages.append(
                {
                    "page": page_number + 1,
                    "text": page_text,
                    "has_text": bool(page_text),
                }
            )

            if page_text:
                combined_parts.append(
                    f"--- PAGE {page_number + 1} ---\n{page_text}"
                )
                characters_extracted += len(page_text)

            if truncated and characters_extracted >= MAX_EXTRACTED_CHARACTERS:
                break

        full_text = "\n\n".join(combined_parts)
        has_extractable_text = bool(full_text.strip())

        response_data = {
            "success": True,
            "syllabus": {
                "id": syllabus.pk,
                "title": syllabus.title,
                "exam": str(syllabus.subject.exam),
                "subject": str(syllabus.subject),
            },
            "page_count": total_pages,
            "pages_processed": len(extracted_pages),
            "has_extractable_text": has_extractable_text,
            "truncated": truncated,
            "character_count": len(full_text),
            "pages": extracted_pages,
            "full_text": full_text,
        }

        if not has_extractable_text:
            response_data["message"] = (
                "No selectable text was found. "
                "This may be a scanned PDF requiring OCR."
            )
        elif truncated:
            response_data["message"] = (
                "The PDF text was partially extracted because the safety "
                "limit was reached. Process the document in smaller sections."
            )

        return JsonResponse(response_data)

    except (PdfReadError, ValueError):
        logger.exception(
            "Invalid or unreadable PDF for syllabus %s",
            syllabus.pk,
        )
        return JsonResponse(
            {
                "success": False,
                "error": "The uploaded file could not be read as a valid PDF.",
            },
            status=422,
        )

    except Exception:
        logger.exception(
            "Unexpected error while opening or processing PDF for syllabus %s",
            syllabus.pk,
        )
        return JsonResponse(
            {
                "success": False,
                "error": (
                    "The syllabus PDF could not be opened or processed. "
                    "Check the Render application logs for the detailed error."
                ),
            },
            status=500,
        )
