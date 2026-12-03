
import secrets
import requests

from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password
from django.core import signing
from django.core.mail import send_mail
from django.utils import timezone

from .models import PhoneVerificationChallenge


EMAIL_TOKEN_SALT = "pupilaura.accounts.email-verification"
EMAIL_TOKEN_MAX_AGE = 60 * 60 * 24
PHONE_OTP_MINUTES = 5
PHONE_OTP_MAX_ATTEMPTS = 5


def send_verification_email(user, request):
    token = signing.dumps(
        {
            "user_id": user.pk,
            "email": user.email,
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

    return send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )


def verify_email_token(token):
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

    from .models import User

    user = User.objects.filter(
        pk=payload.get("user_id"),
        email__iexact=payload.get("email", ""),
    ).first()

    if user is None:
        return None, "invalid"

    if not user.email_verified:
        user.email_verified = True
        user.save(update_fields=["email_verified"])

    return user, "success"


def send_termii_otp(phone_number, otp):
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
            "sms": f"Your PupilAura verification code is {otp}. "
                   f"It expires in {PHONE_OTP_MINUTES} minutes.",
            "type": "plain",
            "channel": "generic",
        },
        timeout=15,
    )
    response.raise_for_status()

    result = response.json()
    if result.get("code") not in (None, "ok", "200"):
        raise RuntimeError("Termii did not accept the SMS request.")

    return result


def create_phone_otp(user):
    otp = f"{secrets.randbelow(1_000_000):06d}"

    # Invalidate outstanding codes before issuing a new one.
    PhoneVerificationChallenge.objects.filter(
        user=user,
        consumed=False,
    ).update(consumed=True)

    challenge = PhoneVerificationChallenge.objects.create(
        user=user,
        code_hash=make_password(otp),
        expires_at=timezone.now() + timedelta(
            minutes=PHONE_OTP_MINUTES
        ),
    )

    send_termii_otp(user.phone_number, otp)
    return challenge


def verify_phone_otp(user, otp):
    challenge = PhoneVerificationChallenge.objects.filter(
        user=user,
        consumed=False,
        expires_at__gt=timezone.now(),
    ).first()

    if challenge is None:
        return False, "Your code has expired. Request a new one."

    if challenge.attempts >= PHONE_OTP_MAX_ATTEMPTS:
        challenge.consumed = True
        challenge.save(update_fields=["consumed"])
        return False, "Too many attempts. Request a new code."

    challenge.attempts += 1

    if not check_password(otp, challenge.code_hash):
        challenge.save(update_fields=["attempts"])
        return False, "Incorrect verification code."

    challenge.consumed = True
    challenge.save(update_fields=["attempts", "consumed"])

    user.phone_verified = True
    user.save(update_fields=["phone_verified"])

    return True, "Phone number verified."
