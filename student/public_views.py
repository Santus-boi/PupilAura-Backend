
import logging
import os

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods


logger = logging.getLogger(__name__)


def about_us(request):
    return render(
        request,
        "public_pages/about.html",
    )


def why_choose_us(request):
    return render(
        request,
        "public_pages/why_choose_us.html",
    )


@require_http_methods(["GET", "POST"])
def contact_us(request):
    if request.method == "GET":
        return render(
            request,
            "public_pages/contact.html",
            {
                "form_data": {},
            },
        )

    form_data = {
        "name": request.POST.get("name", "").strip(),
        "email": request.POST.get("email", "").strip(),
        "category": request.POST.get("category", "").strip(),
        "subject": request.POST.get("subject", "").strip(),
        "message": request.POST.get("message", "").strip(),
    }

    errors = []

    allowed_categories = {
        "General enquiry",
        "Technical support",
        "School learning",
        "Exam preparation",
        "Technology Academy",
        "Partnership",
        "Feedback or suggestion",
        "Other",
    }

    if not form_data["name"]:
        errors.append("Please enter your full name.")
    elif len(form_data["name"]) > 100:
        errors.append("Your name must not exceed 100 characters.")

    if not form_data["email"]:
        errors.append("Please enter your email address.")
    elif len(form_data["email"]) > 254:
        errors.append("Your email address is too long.")
    else:
        try:
            validate_email(form_data["email"])
        except ValidationError:
            errors.append("Please enter a valid email address.")

    if form_data["category"] not in allowed_categories:
        errors.append("Please select a valid enquiry category.")

    if not form_data["subject"]:
        errors.append("Please enter a subject.")
    elif len(form_data["subject"]) > 150:
        errors.append("Your subject must not exceed 150 characters.")

    if not form_data["message"]:
        errors.append("Please enter your message.")
    elif len(form_data["message"]) > 5000:
        errors.append("Your message must not exceed 5,000 characters.")

    if errors:
        return render(
            request,
            "public_pages/contact.html",
            {
                "form_data": form_data,
                "form_errors": errors,
            },
            status=400,
        )

    recipient = getattr(
        settings,
        "CONTACT_EMAIL",
        "",
    ) or os.getenv("CONTACT_EMAIL", "").strip()

    if not recipient:
        messages.error(
            request,
            "The contact service is temporarily unavailable. "
            "Please try again later.",
        )

        return render(
            request,
            "public_pages/contact.html",
            {
                "form_data": form_data,
            },
            status=503,
        )

    email_body = f"""
A new enquiry has been submitted through the PupilAura website.

SENDER DETAILS
--------------
Name: {form_data["name"]}
Email: {form_data["email"]}
Category: {form_data["category"]}

ENQUIRY
-------
Subject: {form_data["subject"]}

Message:
{form_data["message"]}

--------------
This message was submitted through the PupilAura contact form.
"""

    try:
        email = EmailMessage(
            subject=(
                f"PupilAura Contact Enquiry - "
                f"{form_data['category']}"
            ),
            body=email_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient],
            reply_to=[form_data["email"]],
        )

        email.send(fail_silently=False)

    except Exception:
        logger.exception(
            "PupilAura contact form email delivery failed."
        )

        messages.error(
            request,
            "We could not send your message right now. "
            "Please try again later.",
        )

        return render(
            request,
            "public_pages/contact.html",
            {
                "form_data": form_data,
            },
            status=503,
        )

    messages.success(
        request,
        "Your message has been sent successfully. "
        "Thank you for contacting PupilAura.",
    )

    return redirect("contact_us")
