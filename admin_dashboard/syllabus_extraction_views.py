
import logging
from io import BytesIO
from urllib.parse import urlparse

import cloudinary
import cloudinary.api
import requests

from django.conf import settings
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
MAX_PDF_BYTES = 25 * 1024 * 1024


def get_cloudinary_pdf_bytes(file_name):
    """
    Retrieve a raw PDF through Cloudinary's authenticated Admin API.

    This avoids the storage backend's incorrect v1 delivery URL.
    """

    cloudinary_settings = getattr(
        settings,
        "CLOUDINARY_STORAGE",
        {},
    )

    cloud_name = cloudinary_settings.get("CLOUD_NAME")
    api_key = cloudinary_settings.get("API_KEY")
    api_secret = cloudinary_settings.get("API_SECRET")

    if not all([cloud_name, api_key, api_secret]):
        raise RuntimeError(
            "Cloudinary credentials are missing from Django settings."
        )

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=api_key,
        api_secret=api_secret,
        secure=True,
    )

    # For raw PDF uploads, the public ID includes the file extension.
    resource = cloudinary.api.resource(
        file_name,
        resource_type="raw",
        type="upload",
    )

    secure_url = resource.get("secure_url")

    if not secure_url:
        raise RuntimeError(
            "Cloudinary did not return a secure delivery URL."
        )

    parsed_url = urlparse(secure_url)

    if (
        parsed_url.scheme != "https"
        or parsed_url.hostname != "res.cloudinary.com"
    ):
        raise RuntimeError(
            "Cloudinary returned an unexpected delivery URL."
        )

    response = requests.get(
        secure_url,
        timeout=(10, 60),
        stream=True,
    )

    response.raise_for_status()

    pdf_parts = []
    downloaded_bytes = 0

    try:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if not chunk:
                continue

            downloaded_bytes += len(chunk)

            if downloaded_bytes > MAX_PDF_BYTES:
                raise ValueError(
                    "The PDF exceeds the 25 MB processing limit."
                )

            pdf_parts.append(chunk)

    finally:
        response.close()

    pdf_bytes = b"".join(pdf_parts)

    if not pdf_bytes:
        raise ValueError("Cloudinary returned an empty PDF.")

    if not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError(
            "The downloaded file does not have a valid PDF signature."
        )

    return pdf_bytes


@admin_required
@require_GET
def extract_syllabus_text(request, syllabus_id):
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
                "error": "This syllabus does not have an uploaded PDF.",
            },
            status=404,
        )

    try:
        # Do not use syllabus.pdf_file.open() here.
        # That method triggers the faulty Cloudinary storage URL.
        pdf_bytes = get_cloudinary_pdf_bytes(
            syllabus.pdf_file.name
        )

        reader = PdfReader(
            BytesIO(pdf_bytes),
            strict=False,
        )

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
                page_text = (
                    reader.pages[page_number].extract_text() or ""
                )

            except Exception:
                logger.exception(
                    "Text extraction failed on page %s of syllabus %s",
                    page_number + 1,
                    syllabus.pk,
                )
                page_text = ""

            remaining = (
                MAX_EXTRACTED_CHARACTERS - characters_extracted
            )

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

            if (
                truncated
                and characters_extracted >= MAX_EXTRACTED_CHARACTERS
            ):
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
                "The PDF text was partially extracted because the "
                "processing limit was reached."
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
                "error": (
                    "The uploaded file could not be read as a valid PDF."
                ),
            },
            status=422,
        )

    except requests.RequestException:
        logger.exception(
            "Cloudinary PDF download failed for syllabus %s",
            syllabus.pk,
        )

        return JsonResponse(
            {
                "success": False,
                "error": (
                    "Cloudinary could not deliver the syllabus PDF. "
                    "Check the Render application logs."
                ),
            },
            status=502,
        )

    except Exception:
        logger.exception(
            "Unexpected error while extracting syllabus %s",
            syllabus.pk,
        )

        return JsonResponse(
            {
                "success": False,
                "error": (
                    "The syllabus PDF could not be processed. "
                    "Check the Render application logs."
                ),
            },
            status=500,
        )
