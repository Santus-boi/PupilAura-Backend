
import os
from email.utils import parseaddr

import requests
from django.core.mail.backends.base import BaseEmailBackend
from django.conf import settings


class BrevoEmailBackend(BaseEmailBackend):
    """
    Django email backend using Brevo's HTTPS transactional email API.
    """

    api_url = "https://api.brevo.com/v3/smtp/email"

    def __init__(self, fail_silently=False, **kwargs):
        super().__init__(fail_silently=fail_silently, **kwargs)
        self.api_key = os.getenv("BREVO_API_KEY", "").strip()

    def send_messages(self, email_messages):
        if not email_messages:
            return 0

        if not self.api_key:
            if self.fail_silently:
                return 0
            raise RuntimeError("BREVO_API_KEY is not configured.")

        sent_count = 0

        for message in email_messages:
            try:
                self._send_message(message)
                sent_count += 1
            except Exception:
                if not self.fail_silently:
                    raise

        return sent_count

    def _send_message(self, message):
        sender_name, sender_email = parseaddr(
            message.from_email or settings.DEFAULT_FROM_EMAIL
        )

        if not sender_email:
            raise ValueError("A valid sender email is required.")

        payload = {
            "sender": {
                "name": sender_name or "PupilAura",
                "email": sender_email,
            },
            "to": [
                {"email": address}
                for address in message.to
            ],
            "subject": message.subject,
        }

        if message.body:
            if message.content_subtype == "html":
                payload["htmlContent"] = message.body
            else:
                payload["textContent"] = message.body

        for content, mimetype in getattr(message, "alternatives", []):
            if mimetype == "text/html":
                payload["htmlContent"] = content
            elif mimetype == "text/plain":
                payload["textContent"] = content

        if message.cc:
            payload["cc"] = [
                {"email": address}
                for address in message.cc
            ]

        if message.bcc:
            payload["bcc"] = [
                {"email": address}
                for address in message.bcc
            ]

        if message.reply_to:
            payload["replyTo"] = {
                "email": message.reply_to[0]
            }

        if message.extra_headers:
            payload["headers"] = {
                str(key): str(value)
                for key, value in message.extra_headers.items()
            }

        response = requests.post(
            self.api_url,
            headers={
                "accept": "application/json",
                "api-key": self.api_key,
                "content-type": "application/json",
            },
            json=payload,
            timeout=(5, 15),
        )

        response.raise_for_status()
        return True
