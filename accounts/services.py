
import os
import secrets
from datetime import timedelta
from email.utils import parseaddr

import requests

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core import signing
from django.db import transaction
from django.utils import timezone

from .models import PhoneVerificationChallenge, User


EMAIL_TOKEN_SALT = "pupilaura.accounts.email-verification"
EMAIL_TOKEN_MAX_AGE = 60 * 60 * 24

PHONE_OTP_MINUTES = 5
PHONE_OTP_MAX_ATTEMPTS = 5


def send_verification_email(user, request):
    """
    Generate and send a time-limited email verification link
    through the Brevo HTTPS API.
    """
    api_key = os.getenv("BREVO_API_KEY", "").strip()

    if not api_key:
        raise RuntimeError("Brevo API key is not configured.")

    token = signing.dumps(
        {
    "version": 2,
    "user_id": user.pk,
    "email": user.email,
    "last_login": (
        user.last_login.isoformat()
        if user.last_login
        else None
    ),
},
        salt=EMAIL_TOKEN_SALT,
    )

    verification_url = request.build_absolute_uri(
        f"/accounts/verify-email/{token}/"
    )

    subject = "Verify your PupilAura email"

    message = (
        f"Hello {user.username},\n\n"
        "Verify your email address by opening this link:\n"
        f"{verification_url}\n\n"
        "This link expires in 24 hours. If you did not create "
        "this account, you can ignore this email."
    )

    sender_name, sender_email = parseaddr(
        settings.DEFAULT_FROM_EMAIL
    )

    if not sender_email:
        raise RuntimeError("Brevo sender email is not configured.")

    payload = {
        "sender": {
            "name": sender_name or "PupilAura",
            "email": sender_email,
        },
        "to": [
            {
                "email": user.email,
                "name": user.username,
            }
        ],
        "subject": subject,
        "textContent": message,
    }

    response = requests.post(
        "https://api.brevo.com/v3/smtp/email",
        headers={
            "accept": "application/json",
            "api-key": api_key,
            "content-type": "application/json",
        },
        json=payload,
        timeout=(5, 15),
    )

    response.raise_for_status()

    return 1



def verify_email_token(token):
    """
    Validate a time-limited, single-use email verification token.
    """

    try:
        payload = signing.loads(
            token,
            salt=EMAIL_TOKEN_SALT,
            max_age=EMAIL_TOKEN_MAX_AGE,
        )

    except signing.SignatureExpired:
        return None, "expired"

    except signing.BadSignature:
        return None, "invalid"

    if not isinstance(payload, dict):
        return None, "invalid"

    if payload.get("version") != 2:
        return None, "invalid"

    user_id = payload.get("user_id")
    email = payload.get("email")

    if not user_id or not isinstance(email, str):
        return None, "invalid"

    user = User.objects.filter(
        pk=user_id,
        email__iexact=email,
    ).first()

    if user is None:
        return None, "invalid"

    token_last_login = payload.get("last_login")

    current_last_login = (
        user.last_login.isoformat()
        if user.last_login
        else None
    )

    # A successful login changes last_login and invalidates
    # this verification link.
    if token_last_login != current_last_login:
        return None, "invalid"

    if if not user.email_verified:
    user.email_verified = True
    user.last_login = timezone.now()

    user.save(
        update_fields=[
            "email_verified",
            "last_login",
        ]
    )
    return user, "success"


def send_termii_otp(phone_number, otp):
    """
    Send an OTP through the Termii SMS API.
    """
    api_key = getattr(settings, "TERMII_API_KEY", "")
    sender_id = getattr(settings, "TERMII_SENDER_ID", "")

    base_url = getattr(
        settings,
        "TERMII_BASE_URL",
        "https://api.ng.termii.com",
    )

    if not api_key or not sender_id:
        raise RuntimeError("Termii is not configured.")

    response = requests.post(
        f"{base_url.rstrip('/')}/api/sms/send",
        json={
            "api_key": api_key,
            "to": phone_number,
            "from": sender_id,
            "sms": (
                f"Your PupilAura verification code is {otp}. "
                f"It expires in {PHONE_OTP_MINUTES} minutes."
            ),
            "type": "plain",
            "channel": "generic",
        },
        timeout=15,
    )

    response.raise_for_status()

    try:
        result = response.json()
    except ValueError as error:
        raise RuntimeError(
            "Termii returned an invalid response."
        ) from error

    if not isinstance(result, dict):
        raise RuntimeError("Termii returned an unexpected response.")

    response_code = result.get("code")

    if response_code is not None:
        if str(response_code).lower() not in ("ok", "200"):
            raise RuntimeError(
                "Termii did not accept the SMS request."
            )

    return result


def create_phone_otp(user):
    """
    Create a new OTP, invalidate older challenges and send the SMS.

    If SMS delivery fails, the newly created challenge is invalidated.
    """
    if not user.phone_number:
        raise ValueError(
            "The account does not have a phone number."
        )

    if user.phone_verified:
        raise ValueError(
            "The phone number is already verified."
        )

    otp = f"{secrets.randbelow(1_000_000):06d}"

    with transaction.atomic():
        locked_user = User.objects.select_for_update().get(
            pk=user.pk
        )

        if not locked_user.phone_number:
            raise ValueError(
                "The account does not have a phone number."
            )

        if locked_user.phone_verified:
            raise ValueError(
                "The phone number is already verified."
            )

        PhoneVerificationChallenge.objects.filter(
            user=locked_user,
            consumed=False,
        ).update(consumed=True)

        challenge = PhoneVerificationChallenge.objects.create(
            user=locked_user,
            code_hash=make_password(otp),
            expires_at=timezone.now() + timedelta(
                minutes=PHONE_OTP_MINUTES
            ),
        )

    try:
        send_termii_otp(locked_user.phone_number, otp)

    except Exception:
        challenge.consumed = True
        challenge.save(update_fields=["consumed"])
        raise

    return challenge


def verify_phone_otp(user, otp):
    """
    Verify the latest outstanding OTP.

    A maximum of five incorrect attempts is allowed.
    The challenge is consumed after successful verification,
    expiration or the fifth incorrect attempt.
    """
    with transaction.atomic():
        challenge = (
            PhoneVerificationChallenge.objects
            .select_for_update()
            .filter(
                user=user,
                consumed=False,
            )
            .order_by("-created_at", "-pk")
            .first()
        )

        if challenge is None:
            return False, "No active code exists. Request a new one."

        if challenge.expires_at <= timezone.now():
            challenge.consumed = True
            challenge.save(update_fields=["consumed"])

            return False, "Your code has expired. Request a new one."

        if challenge.attempts >= PHONE_OTP_MAX_ATTEMPTS:
            challenge.consumed = True
            challenge.save(update_fields=["consumed"])

            return False, "Too many attempts. Request a new code."

        if not check_password(otp, challenge.code_hash):
            challenge.attempts += 1

            update_fields = ["attempts"]

            if challenge.attempts >= PHONE_OTP_MAX_ATTEMPTS:
                challenge.consumed = True
                update_fields.append("consumed")

            challenge.save(update_fields=update_fields)

            if challenge.consumed:
                return (
                    False,
                    "Too many attempts. Request a new code.",
                )

            return False, "Incorrect verification code."

        challenge.consumed = True
        challenge.save(update_fields=["consumed"])

        locked_user = User.objects.select_for_update().get(
            pk=user.pk
        )

        locked_user.phone_verified = True
        locked_user.save(update_fields=["phone_verified"])

    return True, "Phone number verified."
